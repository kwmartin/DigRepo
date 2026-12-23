# Package marker: unittest discover (the gate sync/sync.py runs on the staged tree) refuses a
# start directory without it — without this file every sync with a tests/ folder would be refused
# with an ImportError counted as a test failure. Added 2026-12-07.