#!/bin/bash
# Bash script for Fedora 44: 8-Player Shooter Compression Benchmark
# Captures state from monitor database and runs CloudArena compression tests

set -e

# Default parameters
MONITOR_DB="../project/thin_client/thin_client/monitor/cloud_arena_monitor.db"
OUTPUT_DIR="results_shooter_8p_202612"
TRIALS=5
WARMUP=2
SESSION_ID=""
LIVE_MODE=false
LIVE_DURATION=180

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --db)
            MONITOR_DB="$2"
            shift 2
            ;;
        --output)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        --trials)
            TRIALS="$2"
            shift 2
            ;;
        --warmup)
            WARMUP="$2"
            shift 2
            ;;
        --session)
            SESSION_ID="$2"
            shift 2
            ;;
        --live)
            LIVE_MODE=true
            shift
            ;;
        --live-duration)
            LIVE_DURATION="$2"
            shift 2
            ;;
        --help)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --db PATH            Monitor database path (default: ../project/.../cloud_arena_monitor.db)"
            echo "  --output DIR         Output directory (default: results_shooter_8p_202612)"
            echo "  --trials N           Number of trials (default: 5)"
            echo "  --warmup N           Number of warmup runs (default: 2)"
            echo "  --session ID         Specific session ID to extract"
            echo "  --live               Capture from live WebSocket instead of database"
            echo "  --live-duration SEC  Live capture duration in seconds (default: 180)"
            echo "  --help               Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0 --trials 10 --warmup 3"
            echo "  $0 --live --live-duration 300"
            echo "  $0 --session exp022-S001 --output custom_results/"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}========================================${NC}"
echo -e "${CYAN}CloudArena Shooter Compression Benchmark${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""

# Check Python
echo -e "${YELLOW}[1/5] Checking Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}ERROR: python3 not found${NC}"
    echo -e "${YELLOW}Install with: sudo dnf install python3${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo -e "${GREEN}      Found: $PYTHON_VERSION${NC}"

# Check required libraries
echo ""
echo -e "${YELLOW}[2/5] Checking dependencies...${NC}"

check_library() {
    local lib=$1
    if python3 -c "import $lib; print($lib.__version__)" 2>/dev/null; then
        local version=$(python3 -c "import $lib; print($lib.__version__)")
        echo -e "${GREEN}      $lib : $version${NC}"
        return 0
    else
        echo -e "${RED}      $lib : MISSING${NC}"
        echo -e "${YELLOW}      Install with: pip3 install $lib${NC}"
        return 1
    fi
}

ALL_DEPS_OK=true
for lib in numpy zstandard lz4; do
    if ! check_library $lib; then
        ALL_DEPS_OK=false
    fi
done

if [ "$ALL_DEPS_OK" = false ]; then
    echo ""
    echo -e "${RED}ERROR: Missing dependencies${NC}"
    echo -e "${YELLOW}Install all with: pip3 install numpy zstandard lz4${NC}"
    exit 1
fi

# Create output directory
echo ""
echo -e "${YELLOW}[3/5] Creating output directory...${NC}"
if [ ! -d "$OUTPUT_DIR" ]; then
    mkdir -p "$OUTPUT_DIR"
    echo -e "${GREEN}      Created: $OUTPUT_DIR${NC}"
else
    echo -e "${GREEN}      Exists: $OUTPUT_DIR${NC}"
fi

# Step 1: Capture state trace
echo ""
echo -e "${YELLOW}[4/5] Capturing state trace...${NC}"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
TRACE_FILE="$OUTPUT_DIR/trace_$TIMESTAMP.jsonl"

if [ "$LIVE_MODE" = true ]; then
    echo -e "${CYAN}      Mode: Live capture from WebSocket${NC}"
    echo -e "${CYAN}      Duration: $LIVE_DURATION seconds${NC}"
    
    # Check if websockets is installed
    if python3 -c "import websockets" 2>/dev/null; then
        python3 state_logger.py --live ws://localhost:8901/ws --output "$TRACE_FILE" --duration $LIVE_DURATION
    else
        echo -e "${YELLOW}      WARNING: websockets library not installed${NC}"
        echo -e "${YELLOW}      Install with: pip3 install websockets${NC}"
        echo -e "${YELLOW}      Falling back to database mode...${NC}"
        LIVE_MODE=false
    fi
fi

if [ "$LIVE_MODE" = false ]; then
    echo -e "${CYAN}      Mode: Database extraction${NC}"
    echo -e "${CYAN}      Database: $MONITOR_DB${NC}"
    
    if [ ! -f "$MONITOR_DB" ]; then
        echo -e "${RED}      ERROR: Database not found: $MONITOR_DB${NC}"
        echo -e "${YELLOW}      Make sure the monitor has recorded at least one session.${NC}"
        exit 1
    fi
    
    if [ -n "$SESSION_ID" ]; then
        echo -e "${CYAN}      Session ID: $SESSION_ID${NC}"
        python3 state_logger.py --db "$MONITOR_DB" --session "$SESSION_ID" --output "$TRACE_FILE"
    else
        echo -e "${CYAN}      Session ID: (latest)${NC}"
        python3 state_logger.py --db "$MONITOR_DB" --output "$TRACE_FILE"
    fi
fi

if [ ! -f "$TRACE_FILE" ]; then
    echo -e "${RED}      ERROR: Trace file not created: $TRACE_FILE${NC}"
    exit 1
fi

TRACE_SIZE=$(stat -f%z "$TRACE_FILE" 2>/dev/null || stat -c%s "$TRACE_FILE")
TRACE_SIZE_KB=$(echo "scale=2; $TRACE_SIZE / 1024" | bc)
echo -e "${GREEN}      SUCCESS: $TRACE_FILE ($TRACE_SIZE_KB KB)${NC}"

# Step 2: Run compression benchmark
echo ""
echo -e "${YELLOW}[5/5] Running compression benchmark...${NC}"
echo -e "${CYAN}      Trials: $TRIALS + $WARMUP warmup${NC}"
echo -e "${CYAN}      Techniques: Baseline, Zstandard, LZ4, Delta+Zstd, Delta+LZ4, Quant4+Zstd${NC}"
echo ""

python3 benchmark_replay.py --trace "$TRACE_FILE" --output "$OUTPUT_DIR" --trials $TRIALS --warmup $WARMUP

# Success summary
echo ""
echo -e "${CYAN}========================================${NC}"
echo -e "${GREEN}BENCHMARK COMPLETE${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""
echo -e "${YELLOW}Output files:${NC}"
echo -e "  - Trace: $TRACE_FILE"
echo -e "  - Results: $OUTPUT_DIR/shooter_compression_results.csv"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo -e "  1. Review results: $OUTPUT_DIR/shooter_compression_results.csv"
echo -e "  2. Compare with CloudArena paper data: research_audit_output/experimental_results/"
echo -e "  3. Run multiple trials: Increase --trials parameter for statistical significance"
echo ""
echo -e "${YELLOW}To run again with different parameters:${NC}"
echo -e "  ./run_shooter_benchmark_fedora.sh --trials 10 --warmup 3"
echo -e "  ./run_shooter_benchmark_fedora.sh --live --live-duration 300"
echo ""
