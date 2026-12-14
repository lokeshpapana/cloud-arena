# CloudArena — Run Automated Multiplayer Tests
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host " 🧪 RUNNING STAGE 9 MULTIPLAYER & LOAD TESTS (8 SIMULATED CLIENTS) 🧪 " -ForegroundColor Cyan
Write-Host "========================================================================" -ForegroundColor Cyan

docker compose run --rm test-runner
