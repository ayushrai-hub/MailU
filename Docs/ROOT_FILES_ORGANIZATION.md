# Root Directory File Organization

This document explains the organization of files in the MailU project root directory.

## Files Kept in Root

These files remain in the root directory for easy access and standard project structure:

### Essential Project Files
- **README.md** - Main project documentation (standard location)
- **requirements.txt** - Python dependencies (standard location)
- **app.py** - Main Streamlit application entry point
- **openmemory.md** - OpenMemory project guide

### Configuration Files
- **.env** - Environment variables (gitignored)
- **token.enc** - Encrypted OAuth token (gitignored)
- **mailu.db** - SQLite database (gitignored)
- **.gitignore** - Git ignore rules

### Docker Files
- **Dockerfile** - Docker image definition
- **docker-compose.yml** - Docker Compose configuration

## Files Moved to Subdirectories

### Documentation → `docs/`
- **APPLICATION_STATUS.md** → `docs/misc/`
- **FEATURE_TEST_REPORT.md** → `docs/testing/`
- **MANUAL_TESTING_GUIDE.md** → `docs/testing/`
- **TESTING_SUMMARY.md** → `docs/testing/`
- **QUICK_AUTH_SETUP.md** → `docs/setup/`
- **SETUP_AUTHENTICATION.md** → `docs/setup/`
- **REMOVE_SOURCERY.md** → `docs/misc/`

### Test Files → `tests/`
- **test_all_features.py** → `tests/`
- **test_app_features.py** → `tests/`

### Data Files → `data/raw/`
- **emails.json** → `data/raw/` (if exists)

## Directory Structure

```
MailU/
├── README.md                    # Main documentation
├── requirements.txt            # Dependencies
├── app.py                      # Streamlit app entry point
├── openmemory.md              # OpenMemory guide
├── Dockerfile                  # Docker config
├── docker-compose.yml         # Docker Compose config
├── .env                        # Environment variables (gitignored)
├── .gitignore                  # Git ignore rules
├── docs/                       # Documentation
│   ├── misc/                  # Miscellaneous docs
│   ├── testing/               # Testing documentation
│   └── setup/                 # Setup guides
├── tests/                      # Test files
├── data/                       # Data files
│   └── raw/                   # Raw data (emails.json)
└── ... (other directories)
```

## Rationale

### Why Keep Some Files in Root?
- **README.md**: Standard location for project documentation
- **requirements.txt**: Standard Python project convention
- **app.py**: Main entry point, easier to find in root
- **Docker files**: Standard location for containerization files
- **Config files**: Standard location for environment/config files

### Why Move Other Files?
- **Documentation**: Better organization, easier to find related docs
- **Test files**: Standard Python project structure (tests/ directory)
- **Data files**: Organized data storage structure

## Updating References

If any scripts or documentation reference moved files, update paths:
- `test_all_features.py` → `tests/test_all_features.py`
- `FEATURE_TEST_REPORT.md` → `docs/testing/FEATURE_TEST_REPORT.md`
- etc.

## Reorganizing

To reorganize files again, run:
```bash
./organize_root_files.sh
```

Or manually move files following the structure above.
