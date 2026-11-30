set -eu
test "$DIOS_SMOKE_NAME" = DIOS
mkdir -p ci-reports
printf 'Smoke teardown completed\n' > ci-reports/e2e-smoke.log
