#!/bin/bash
# Quick import script for Alcampo products

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
SQLITE_DB="../data_ini/alcampo_nutricion.db"
SUPERMARKET="Alcampo"

# Resolve relative path
if [[ "$SQLITE_DB" == "../../"* ]]; then
    SQLITE_DB="$PROJECT_ROOT/$SQLITE_DB"
fi

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}   Alcampo Products Import Tool${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Check if database exists
if [ ! -f "$SQLITE_DB" ]; then
    echo -e "${RED}❌ Error: SQLite database not found at:${NC}"
    echo -e "${RED}   $SQLITE_DB${NC}\n"
    exit 1
fi

echo -e "${GREEN}✅ Database found:${NC} $SQLITE_DB\n"

# Check if PostgreSQL is running
echo -e "${YELLOW}Checking PostgreSQL connection...${NC}"
cd "$PROJECT_ROOT"

# Parse arguments
DRY_RUN=false
PREVIEW=false
BATCH_SIZE=100

while [[ $# -gt 0 ]]; do
    case $1 in
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --preview)
            PREVIEW=true
            shift
            ;;
        --batch-size)
            BATCH_SIZE="$2"
            shift 2
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            exit 1
            ;;
    esac
done

# Run the import script
echo -e "\n${BLUE}Running import script...${NC}\n"

if [ "$PREVIEW" = true ]; then
    echo -e "${YELLOW}Preview mode - showing sample products${NC}\n"
    python3 scripts/import_alcampo.py \
        --sqlite-path "$SQLITE_DB" \
        --supermarket "$SUPERMARKET" \
        --batch-size "$BATCH_SIZE" \
        --preview
elif [ "$DRY_RUN" = true ]; then
    echo -e "${YELLOW}Dry run mode - no changes will be saved${NC}\n"
    python3 scripts/import_alcampo.py \
        --sqlite-path "$SQLITE_DB" \
        --supermarket "$SUPERMARKET" \
        --batch-size "$BATCH_SIZE" \
        --dry-run
else
    echo -e "${YELLOW}Starting actual import...${NC}"
    echo -e "${YELLOW}This may take several minutes depending on database size${NC}\n"
    python3 scripts/import_alcampo.py \
        --sqlite-path "$SQLITE_DB" \
        --supermarket "$SUPERMARKET" \
        --batch-size "$BATCH_SIZE"
fi

EXIT_CODE=$?

echo ""
if [ $EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}✅ Import completed successfully${NC}\n"
else
    echo -e "${RED}❌ Import failed with errors${NC}\n"
fi

exit $EXIT_CODE
