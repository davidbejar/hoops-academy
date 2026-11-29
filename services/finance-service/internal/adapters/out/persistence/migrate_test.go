package persistence_test

import (
	"context"
	"strings"
	"testing"
	"testing/fstest"
	"time"

	"hoopsacademy.local/finance/db"
	"hoopsacademy.local/finance/internal/adapters/out/persistence"
	"hoopsacademy.local/finance/internal/testsupport/pgtest"
)

func TestTheMigrationsAreNumberedOneConcernPerFile(t *testing.T) {
	migrations, err := persistence.LoadMigrations(db.Migrations)
	if err != nil {
		t.Fatal(err)
	}
	if len(migrations) < 5 || migrations[0].Version != 1 {
		t.Fatalf("expected V1..V5 at least, got %+v", migrations)
	}
	for i, m := range migrations {
		if m.Version > 29 {
			t.Errorf("V%d: WP118, WP119 and WP123 own V1-V29 only", m.Version)
		}
		if i > 0 && m.Version <= migrations[i-1].Version {
			t.Errorf("not in order: %s after %s", m.Name, migrations[i-1].Name)
		}
	}
}

func TestMigrationFileNamesMustFollowTheConvention(t *testing.T) {
	for _, name := range []string{"V1_settings.sql", "v1__settings.sql", "V1__Settings.sql", "V01__a.sql", "V1__a.txt"} {
		fsys := fstest.MapFS{"migration/" + name: {Data: []byte("select 1;")}}
		if _, err := persistence.LoadMigrations(fsys); err == nil {
			t.Errorf("%s was accepted", name)
		}
	}
	twice := fstest.MapFS{
		"migration/V1__a.sql": {Data: []byte("select 1;")},
		"migration/V1__b.sql": {Data: []byte("select 1;")},
	}
	if _, err := persistence.LoadMigrations(twice); err == nil {
		t.Error("two files with version 1 were accepted")
	}
}

func TestMigratingAgainAppliesNothingAndAChangedFileIsRefused(t *testing.T) {
	database := pgtest.Start(t)
	ctx := context.Background()

	applied, err := persistence.Migrate(ctx, database.MigratorURL, db.Migrations)
	if err != nil {
		t.Fatal(err)
	}
	if applied != 0 {
		t.Errorf("a second run applied %d migrations", applied)
	}

	changed := fstest.MapFS{"migration/V1__settings.sql": {Data: []byte("select 'edited';")}}
	if _, err := persistence.Migrate(ctx, database.MigratorURL, changed); err == nil {
		t.Error("a changed applied migration was accepted")
	}
}

// The chart's init container (TM-01, ADR-0079) starts while the database may still be initialising: it waits for the
// database instead of exiting into the kubelet's back-off, and gives up after its time.
func TestWaitingForTheDatabaseEndsWhenItAnswersOrTheTimeIsUp(t *testing.T) {
	database := pgtest.Start(t)
	ctx := context.Background()
	if err := persistence.WaitForDatabase(ctx, database.MigratorURL, time.Second, 10*time.Millisecond); err != nil {
		t.Fatalf("a running database: %v", err)
	}
	start := time.Now()
	err := persistence.WaitForDatabase(ctx, "postgres://finance_migrator:secret-m@127.0.0.1:1/hoops", 300*time.Millisecond,
		50*time.Millisecond)
	if err == nil || time.Since(start) < 300*time.Millisecond {
		t.Fatalf("an unreachable database: %v after %s", err, time.Since(start))
	}
	if strings.Contains(err.Error(), "secret-m") {
		t.Error("the error repeats the password")
	}
	cancelled, cancel := context.WithCancel(ctx)
	cancel()
	if err := persistence.WaitForDatabase(cancelled, "postgres://x:y@127.0.0.1:1/hoops", time.Minute, time.Second); err == nil {
		t.Error("a cancelled wait returned nil")
	}
}
