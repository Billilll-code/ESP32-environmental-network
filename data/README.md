# data

Local sensor logs and exports go here while developing. CSV files in this
folder, and database files (`*.db`, `*.sqlite`) anywhere in the repository, are
gitignored, so recorded data stays on your machine.

If the repository is inside a cloud-synced folder (OneDrive, Dropbox), keep a
live SQLite database outside it: syncing a file that is being written can
corrupt it. See [research/database-options.md](../research/database-options.md).
