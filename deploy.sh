#!/bin/bash

# 🚀 KnightInfotek Production Context Creator - Deployment Script
# This script automates the deployment process for production use

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check Python version
check_python() {
    if command_exists python3; then
        PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}' | cut -d. -f1,2)
        if [[ "$PYTHON_VERSION" == "3.8" || "$PYTHON_VERSION" == "3.9" || "$PYTHON_VERSION" == "3.10" || "$PYTHON_VERSION" == "3.11" || "$PYTHON_VERSION" == "3.12" ]]; then
            print_success "Python $PYTHON_VERSION found"
            return 0
        else
            print_warning "Python $PYTHON_VERSION found (3.8+ recommended)"
            return 0
        fi
    else
        print_error "Python 3 not found. Please install Python 3.8+"
        return 1
    fi
}

# Function to check Ollama
check_ollama() {
    if command_exists ollama; then
        print_success "Ollama found"
        return 0
    else
        print_warning "Ollama not found. Installing..."
        install_ollama
        return $?
    fi
}

# Function to install Ollama
install_ollama() {
    print_status "Installing Ollama..."
    
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        curl -fsSL https://ollama.ai/install.sh | sh
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        curl -fsSL https://ollama.ai/install.sh | sh
    else
        print_error "Unsupported operating system: $OSTYPE"
        print_status "Please install Ollama manually from https://ollama.ai"
        return 1
    fi
    
    if command_exists ollama; then
        print_success "Ollama installed successfully"
        return 0
    else
        print_error "Ollama installation failed"
        return 1
    fi
}

# Function to start Ollama service
start_ollama() {
    print_status "Starting Ollama service..."
    
    # Check if Ollama is already running
    if curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
        print_success "Ollama service is already running"
        return 0
    fi
    
    # Start Ollama in background
    nohup ollama serve >/dev/null 2>&1 &
    OLLAMA_PID=$!
    
    # Wait for service to start
    print_status "Waiting for Ollama service to start..."
    for i in {1..30}; do
        if curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
            print_success "Ollama service started successfully"
            return 0
        fi
        sleep 1
        echo -n "."
    done
    
    print_error "Ollama service failed to start within 30 seconds"
    return 1
}

# Function to install Python dependencies
install_dependencies() {
    print_status "Installing Python dependencies..."
    
    if [[ -f "knightinfotek_production_requirements.txt" ]]; then
        pip3 install -r knightinfotek_production_requirements.txt
        print_success "Dependencies installed successfully"
        return 0
    else
        print_error "Requirements file not found: knightinfotek_production_requirements.txt"
        return 1
    fi
}

# Function to create environment file
setup_environment() {
    print_status "Setting up environment configuration..."
    
    if [[ -f ".env" ]]; then
        print_warning ".env file already exists. Skipping creation."
        return 0
    fi
    
    if [[ -f "env.template" ]]; then
        cp env.template .env
        print_success "Environment file created from template"
        print_warning "Please edit .env file with your specific configuration"
        return 0
    else
        print_warning "env.template not found. Creating basic .env file..."
        cat > .env << EOF
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_PRIMARY_MODEL=llama3:latest
OLLAMA_TIMEOUT=120

# System Configuration
QUALITY_THRESHOLD=0.8
MAX_RETRIES=3
LOG_LEVEL=INFO
EOF
        print_success "Basic .env file created"
        print_warning "Please edit .env file with your specific configuration"
        return 0
    fi
}

# Function to run deployment
run_deployment() {
    print_status "Running automated deployment..."
    
    if [[ -f "knightinfotek_production_deploy.py" ]]; then
        python3 knightinfotek_production_deploy.py
        return $?
    else
        print_error "Deployment script not found: knightinfotek_production_deploy.py"
        return 1
    fi
}

# Function to create systemd service
create_systemd_service() {
    print_status "Creating systemd service..."
    
    if [[ $EUID -ne 0 ]]; then
        print_warning "This operation requires root privileges"
        print_status "Please run: sudo $0 --systemd"
        return 1
    fi
    
    # Create service file
    cat > /etc/systemd/system/knightinfotek-production.service << EOF
[Unit]
Description=KnightInfotek Production Context Creator
After=network.target

[Service]
Type=simple
User=$SUDO_USER
WorkingDirectory=$(pwd)
ExecStart=$(which python3) knightinfotek_production_context_creator.py
Restart=always
RestartSec=10
Environment=PYTHONPATH=$(pwd)

[Install]
WantedBy=multi-user.target
EOF
    
    # Reload systemd and enable service
    systemctl daemon-reload
    systemctl enable knightinfotek-production
    
    print_success "Systemd service created and enabled"
    print_status "Start with: sudo systemctl start knightinfotek-production"
    print_status "Status: sudo systemctl status knightinfotek-production"
    
    return 0
}

# Function to show usage
show_usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --help, -h          Show this help message"
    echo "  --systemd           Create systemd service (requires root)"
    echo "  --no-deps           Skip dependency installation"
    echo "  --no-ollama         Skip Ollama installation"
    echo "  --no-service        Skip systemd service creation"
    echo ""
    echo "Examples:"
    echo "  $0                  # Full deployment"
    echo "  $0 --systemd        # Create systemd service"
    echo "  sudo $0 --systemd   # Create systemd service with root"
    echo ""
}

# Main deployment function
main() {
    echo "🚀 KnightInfotek Production Context Creator - Deployment"
    echo "========================================================"
    echo ""
    
    # Parse command line arguments
    CREATE_SYSTEMD=false
    INSTALL_DEPS=true
    INSTALL_OLLAMA=true
    CREATE_SERVICE=true
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --help|-h)
                show_usage
                exit 0
                ;;
            --systemd)
                CREATE_SYSTEMD=true
                shift
                ;;
            --no-deps)
                INSTALL_DEPS=false
                shift
                ;;
            --no-ollama)
                INSTALL_OLLAMA=false
                shift
                ;;
            --no-service)
                CREATE_SERVICE=false
                shift
                ;;
            *)
                print_error "Unknown option: $1"
                show_usage
                exit 1
                ;;
        esac
    done
    
    # Check Python
    print_status "Checking Python installation..."
    if ! check_python; then
        exit 1
    fi
    
    # Check Ollama
    if [[ "$INSTALL_OLLAMA" == true ]]; then
        print_status "Checking Ollama installation..."
        if ! check_ollama; then
            exit 1
        fi
        
        print_status "Starting Ollama service..."
        if ! start_ollama; then
            exit 1
        fi
    fi
    
    # Install dependencies
    if [[ "$INSTALL_DEPS" == true ]]; then
        if ! install_dependencies; then
            exit 1
        fi
    fi
    
    # Setup environment
    if ! setup_environment; then
        exit 1
    fi
    
    # Run deployment
    if ! run_deployment; then
        exit 1
    fi
    
    # Create systemd service if requested
    if [[ "$CREATE_SYSTEMD" == true ]] && [[ "$CREATE_SERVICE" == true ]]; then
        if ! create_systemd_service; then
            print_warning "Systemd service creation failed"
        fi
    fi
    
    echo ""
    echo "🎉 Deployment completed successfully!"
    echo ""
    echo "🚀 Next steps:"
    echo "  1. Edit .env file with your configuration"
    echo "  2. Test the system: python3 knightinfotek_production_context_creator.py"
    echo "  3. Check logs: tail -f knightinfotek_production.log"
    echo "  4. Monitor metrics: ls knightinfotek_production/metrics/"
    echo ""
    
    if [[ "$CREATE_SYSTEMD" == true ]]; then
        echo "🔧 Systemd service created:"
        echo "  Start: sudo systemctl start knightinfotek-production"
        echo "  Status: sudo systemctl status knightinfotek-production"
        echo "  Logs: sudo journalctl -u knightinfotek-production -f"
        echo ""
    fi
    
    print_success "Your production system is ready to use!"
}

# Run main function with all arguments
main "$@"
