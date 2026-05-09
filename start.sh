#!/bin/bash
# AI Data Optimizer - Quick Start Script
# Automates setup and provides guided startup

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Print colored message
print_message() {
    local color=$1
    local message=$2
    echo -e "${color}${message}${NC}"
}

print_header() {
    echo ""
    echo "========================================================================"
    echo "  $1"
    echo "========================================================================"
    echo ""
}

# Check if Python is installed
check_python() {
    print_header "Checking Python Installation"
    
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
        print_message "$GREEN" "✓ Python found: $PYTHON_VERSION"
        
        # Check version
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
        
        if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 8 ]; then
            print_message "$GREEN" "✓ Python version is compatible (3.8+)"
            return 0
        else
            print_message "$RED" "✗ Python 3.8 or higher required"
            return 1
        fi
    else
        print_message "$RED" "✗ Python 3 not found"
        print_message "$YELLOW" "Please install Python 3.8+ from https://python.org"
        return 1
    fi
}

# Create virtual environment
setup_venv() {
    print_header "Setting Up Virtual Environment"
    
    if [ -d "venv" ]; then
        print_message "$YELLOW" "Virtual environment already exists"
        read -p "Recreate it? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -rf venv
            python3 -m venv venv
            print_message "$GREEN" "✓ Virtual environment recreated"
        fi
    else
        python3 -m venv venv
        print_message "$GREEN" "✓ Virtual environment created"
    fi
    
    # Activate virtual environment
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
        print_message "$GREEN" "✓ Virtual environment activated"
    else
        print_message "$RED" "✗ Failed to activate virtual environment"
        return 1
    fi
}

# Install dependencies
install_deps() {
    print_header "Installing Dependencies"
    
    print_message "$BLUE" "Installing Python packages..."
    pip install --upgrade pip -q
    pip install -r requirements.txt -q
    
    print_message "$GREEN" "✓ Dependencies installed"
    
    print_message "$BLUE" "Downloading NLTK data..."
    python3 -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('stopwords', quiet=True)"
    
    print_message "$GREEN" "✓ NLTK data downloaded"
}

# Run verification
verify_setup() {
    print_header "Verifying Installation"
    
    python3 setup_verify.py
}

# Show menu
show_menu() {
    print_header "AI Data Optimizer - Quick Start Menu"
    
    echo "What would you like to do?"
    echo ""
    echo "  1) Run interactive demo"
    echo "  2) Process sample document (CLI)"
    echo "  3) Start REST API server"
    echo "  4) Run all usage examples"
    echo "  5) Run tests"
    echo "  6) Open documentation"
    echo "  7) Exit"
    echo ""
}

# Run interactive demo
run_demo() {
    print_header "Running Interactive Demo"
    python3 DEMO.py
}

# Process sample with CLI
run_cli_sample() {
    print_header "Processing Sample Document"
    python3 src/cli.py examples/sample_document.txt --summary
}

# Start API server
start_api() {
    print_header "Starting REST API Server"
    print_message "$BLUE" "Server will start at http://localhost:8000"
    print_message "$BLUE" "API docs available at http://localhost:8000/docs"
    print_message "$YELLOW" "Press Ctrl+C to stop the server"
    echo ""
    python3 src/api_server.py
}

# Run examples
run_examples() {
    print_header "Running Usage Examples"
    python3 examples/usage_examples.py
}

# Run tests
run_tests() {
    print_header "Running Test Suite"
    pytest tests/ -v
}

# Open documentation
open_docs() {
    print_header "Documentation Files"
    echo "Main Documentation:"
    echo "  • README.md           - Project overview"
    echo "  • QUICKSTART.md       - Quick start guide"
    echo "  • PROJECT_SUMMARY.md  - Complete summary"
    echo "  • FILE_MANIFEST.md    - File index"
    echo ""
    echo "Detailed Guides (docs/):"
    echo "  • API.md              - API reference"
    echo "  • USAGE.md            - Usage guide"
    echo "  • ARCHITECTURE.md     - System design"
    echo "  • DEPLOYMENT.md       - Deployment guide"
    echo ""
    read -p "Press Enter to continue..."
}

# Main installation flow
main() {
    clear
    print_message "$BLUE" "
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║       AI Data Observability and Optimization Engine           ║
    ║                   Quick Start Script                          ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    "
    
    # Check if first time setup needed
    if [ ! -d "venv" ] || [ ! -f "venv/bin/activate" ]; then
        print_message "$YELLOW" "First time setup detected"
        echo ""
        
        # Run setup steps
        check_python || exit 1
        setup_venv || exit 1
        install_deps || exit 1
        verify_setup
        
        print_message "$GREEN" "
        ╔═══════════════════════════════════════════════════════════════╗
        ║                    Setup Complete! ✓                          ║
        ╚═══════════════════════════════════════════════════════════════╝
        "
        
        read -p "Press Enter to continue to main menu..."
    else
        # Activate existing venv
        source venv/bin/activate
        print_message "$GREEN" "✓ Using existing virtual environment"
    fi
    
    # Main menu loop
    while true; do
        clear
        show_menu
        read -p "Enter choice [1-7]: " choice
        
        case $choice in
            1)
                run_demo
                read -p "Press Enter to return to menu..."
                ;;
            2)
                run_cli_sample
                read -p "Press Enter to return to menu..."
                ;;
            3)
                start_api
                ;;
            4)
                run_examples
                read -p "Press Enter to return to menu..."
                ;;
            5)
                run_tests
                read -p "Press Enter to return to menu..."
                ;;
            6)
                open_docs
                ;;
            7)
                print_message "$GREEN" "Thanks for using AI Data Optimizer!"
                exit 0
                ;;
            *)
                print_message "$RED" "Invalid option. Please try again."
                sleep 2
                ;;
        esac
    done
}

# Run main function
main
