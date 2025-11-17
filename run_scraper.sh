# Shell script to run the scraper
# Make executable with: chmod +x run_scraper.sh

#!/bin/bash
set -e

echo "=========================================="
echo "Lead Generation Bot - Starting"
echo "Time: $(date)"
echo "=========================================="
echo ""

# Change to script directory
cd "$(dirname "$0")"

# Activate virtual environment (if using one)
# Uncomment if you're using venv:
# source venv/bin/activate

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Create necessary directories
mkdir -p data output logs

# Run the scraper
python3 src/main.py

# Capture exit code
EXIT_CODE=$?

echo ""
echo "=========================================="
if [ $EXIT_CODE -eq 0 ]; then
    echo "✅ Job completed successfully"
else
    echo "❌ Job failed with exit code $EXIT_CODE"
fi
echo "=========================================="

exit $EXIT_CODE
