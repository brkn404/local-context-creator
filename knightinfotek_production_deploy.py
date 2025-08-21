#!/usr/bin/env python3
"""
KnightInfotek Production Deployment Script
=========================================

Automated deployment script for the KnightInfotek Production Context Creator.
Handles system setup, configuration, and health checks.

Author: KnightInfotek
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path
from knightinfotek_production_config import get_config_summary, validate_config

class ProductionDeployer:
    """Production deployment manager"""
    
    def __init__(self):
        self.config = get_config_summary()
        self.deployment_status = {
            "ollama_check": False,
            "directories_created": False,
            "dependencies_installed": False,
            "configuration_validated": False,
            "health_check_passed": False
        }
    
    def deploy(self):
        """Run the complete deployment process"""
        print("🚀 KnightInfotek Production Context Creator - Deployment")
        print("=" * 80)
        
        try:
            # Step 1: Check Ollama
            print("\n📋 Step 1: Checking Ollama Installation...")
            self._check_ollama()
            
            # Step 2: Create directories
            print("\n📁 Step 2: Creating Production Directories...")
            self._create_directories()
            
            # Step 3: Install dependencies
            print("\n📦 Step 3: Installing Dependencies...")
            self._install_dependencies()
            
            # Step 4: Validate configuration
            print("\n⚙️ Step 4: Validating Configuration...")
            self._validate_configuration()
            
            # Step 5: Health check
            print("\n🏥 Step 5: Running Health Check...")
            self._run_health_check()
            
            # Step 6: Deployment summary
            print("\n📊 Step 6: Deployment Summary...")
            self._show_deployment_summary()
            
            print("\n🎉 Deployment completed successfully!")
            print("🚀 Your production system is ready to use!")
            
        except Exception as e:
            print(f"\n❌ Deployment failed: {e}")
            print("Check the logs for detailed error information")
            sys.exit(1)
    
    def _check_ollama(self):
        """Check if Ollama is installed and running"""
        print("   🔍 Checking Ollama installation...")
        
        # Check if ollama command exists
        try:
            result = subprocess.run(['ollama', '--version'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print(f"   ✅ Ollama installed: {result.stdout.strip()}")
            else:
                raise Exception("Ollama command failed")
        except FileNotFoundError:
            print("   ❌ Ollama not found. Installing...")
            self._install_ollama()
        except Exception as e:
            print(f"   ❌ Ollama check failed: {e}")
            raise
        
        # Check if Ollama service is running
        print("   🔍 Checking Ollama service...")
        try:
            result = subprocess.run(['curl', '-s', 'http://localhost:11434/api/tags'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print("   ✅ Ollama service is running")
                self.deployment_status["ollama_check"] = True
            else:
                print("   ⚠️ Ollama service not responding, starting...")
                self._start_ollama_service()
        except Exception as e:
            print(f"   ❌ Ollama service check failed: {e}")
            raise
    
    def _install_ollama(self):
        """Install Ollama if not present"""
        print("   📥 Installing Ollama...")
        
        try:
            if sys.platform == "darwin":  # macOS
                result = subprocess.run(['curl', '-fsSL', 'https://ollama.ai/install.sh'], 
                                      capture_output=True, text=True, timeout=60)
                if result.returncode == 0:
                    print("   ✅ Ollama installation script downloaded")
                    # Run the installation script
                    install_result = subprocess.run(['bash', '-c', result.stdout], 
                                                 timeout=300)
                    if install_result.returncode == 0:
                        print("   ✅ Ollama installed successfully")
                    else:
                        raise Exception("Ollama installation failed")
                else:
                    raise Exception("Failed to download Ollama installation script")
            else:
                print("   ⚠️ Automatic Ollama installation not supported on this platform")
                print("   📖 Please install Ollama manually: https://ollama.ai")
                raise Exception("Manual Ollama installation required")
                
        except Exception as e:
            print(f"   ❌ Ollama installation failed: {e}")
            raise
    
    def _start_ollama_service(self):
        """Start the Ollama service"""
        print("   🚀 Starting Ollama service...")
        
        try:
            # Start Ollama in background
            subprocess.Popen(['ollama', 'serve'], 
                           stdout=subprocess.DEVNULL, 
                           stderr=subprocess.DEVNULL)
            
            # Wait for service to start
            print("   ⏳ Waiting for Ollama service to start...")
            for i in range(30):  # Wait up to 30 seconds
                time.sleep(1)
                try:
                    result = subprocess.run(['curl', '-s', 'http://localhost:11434/api/tags'], 
                                          capture_output=True, text=True, timeout=5)
                    if result.returncode == 0:
                        print("   ✅ Ollama service started successfully")
                        self.deployment_status["ollama_check"] = True
                        return
                except:
                    pass
                print(f"   ⏳ Still waiting... ({i+1}/30)")
            
            raise Exception("Ollama service failed to start within 30 seconds")
            
        except Exception as e:
            print(f"   ❌ Failed to start Ollama service: {e}")
            raise
    
    def _create_directories(self):
        """Create production directories"""
        print("   📁 Creating production directories...")
        
        try:
            for directory in self.config["directories"]:
                Path(directory).mkdir(parents=True, exist_ok=True)
                print(f"   ✅ Created: {directory}")
            
            # Create additional directories
            additional_dirs = [
                "knightinfotek_production/backups",
                "knightinfotek_production/temp"
            ]
            
            for directory in additional_dirs:
                Path(directory).mkdir(parents=True, exist_ok=True)
                print(f"   ✅ Created: {directory}")
            
            self.deployment_status["directories_created"] = True
            
        except Exception as e:
            print(f"   ❌ Failed to create directories: {e}")
            raise
    
    def _install_dependencies(self):
        """Install Python dependencies"""
        print("   📦 Installing Python dependencies...")
        
        try:
            # Check if requirements file exists
            requirements_file = "knightinfotek_production_requirements.txt"
            if not os.path.exists(requirements_file):
                print("   ❌ Requirements file not found")
                raise Exception("Requirements file missing")
            
            # Install dependencies
            result = subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', requirements_file], 
                                  capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                print("   ✅ Dependencies installed successfully")
                self.deployment_status["dependencies_installed"] = True
            else:
                print(f"   ❌ Dependency installation failed: {result.stderr}")
                raise Exception("Dependency installation failed")
                
        except Exception as e:
            print(f"   ❌ Failed to install dependencies: {e}")
            raise
    
    def _validate_configuration(self):
        """Validate the production configuration"""
        print("   ⚙️ Validating configuration...")
        
        try:
            errors = validate_config()
            if errors:
                print("   ❌ Configuration validation failed:")
                for error in errors:
                    print(f"      • {error}")
                raise Exception("Configuration validation failed")
            
            print("   ✅ Configuration is valid")
            self.deployment_status["configuration_validated"] = True
            
        except Exception as e:
            print(f"   ❌ Configuration validation failed: {e}")
            raise
    
    def _run_health_check(self):
        """Run a comprehensive health check"""
        print("   🏥 Running health check...")
        
        try:
            # Test Ollama connection
            print("      🔍 Testing Ollama connection...")
            result = subprocess.run(['curl', '-s', 'http://localhost:11434/api/tags'], 
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode != 0:
                raise Exception("Ollama connection failed")
            
            # Parse available models
            try:
                models_data = json.loads(result.stdout)
                available_models = [model['name'] for model in models_data.get('models', [])]
                print(f"      ✅ Found {len(available_models)} available models")
                
                # Check if primary model is available
                primary_model = self.config["ollama"]["primary_model"]
                if primary_model in available_models:
                    print(f"      ✅ Primary model '{primary_model}' is available")
                else:
                    print(f"      ⚠️ Primary model '{primary_model}' not available")
                    print(f"      📋 Available models: {', '.join(available_models[:5])}{'...' if len(available_models) > 5 else ''}")
                
            except json.JSONDecodeError:
                print("      ⚠️ Could not parse Ollama response")
            
            # Test Python imports
            print("      🔍 Testing Python imports...")
            try:
                import requests
                import dotenv
                print("      ✅ Required Python packages imported successfully")
            except ImportError as e:
                raise Exception(f"Python import failed: {e}")
            
            # Test configuration import
            print("      🔍 Testing configuration import...")
            try:
                from knightinfotek_production_config import get_config_summary
                config = get_config_summary()
                print("      ✅ Configuration imported successfully")
            except Exception as e:
                raise Exception(f"Configuration import failed: {e}")
            
            print("   ✅ Health check passed")
            self.deployment_status["health_check_passed"] = True
            
        except Exception as e:
            print(f"   ❌ Health check failed: {e}")
            raise
    
    def _show_deployment_summary(self):
        """Show deployment summary and next steps"""
        print("   📊 Deployment Summary:")
        
        for step, status in self.deployment_status.items():
            status_icon = "✅" if status else "❌"
            step_name = step.replace("_", " ").title()
            print(f"      {status_icon} {step_name}")
        
        # Show configuration summary
        print(f"\n   ⚙️ Configuration Summary:")
        print(f"      Ollama URL: {self.config['ollama']['base_url']}")
        print(f"      Primary Model: {self.config['ollama']['primary_model']}")
        print(f"      Fallback Models: {', '.join(self.config['ollama']['fallback_models'][:3])}{'...' if len(self.config['ollama']['fallback_models']) > 3 else ''}")
        print(f"      Quality Threshold: {self.config['system']['quality_threshold']}")
        print(f"      Max Retries: {self.config['system']['max_retries']}")
        
        # Show next steps
        print(f"\n   🚀 Next Steps:")
        print(f"      1. Run: python knightinfotek_production_context_creator.py")
        print(f"      2. Check logs: tail -f knightinfotek_production.log")
        print(f"      3. Monitor metrics: ls knightinfotek_production/metrics/")
        print(f"      4. View research: ls knightinfotek_production/research/")
    
    def create_service_file(self):
        """Create systemd service file for production deployment"""
        print("\n🔧 Creating systemd service file...")
        
        try:
            service_content = f"""[Unit]
Description=KnightInfotek Production Context Creator
After=network.target

[Service]
Type=simple
User={os.getenv('USER', 'root')}
WorkingDirectory={os.getcwd()}
ExecStart={sys.executable} knightinfotek_production_context_creator.py
Restart=always
RestartSec=10
Environment=PYTHONPATH={os.getcwd()}

[Install]
WantedBy=multi-user.target
"""
            
            service_file = "/etc/systemd/system/knightinfotek-production.service"
            
            # Check if we have permission to write to systemd directory
            if os.access("/etc/systemd/system", os.W_OK):
                with open(service_file, 'w') as f:
                    f.write(service_content)
                print(f"   ✅ Service file created: {service_file}")
                
                # Reload systemd and enable service
                subprocess.run(['systemctl', 'daemon-reload'])
                subprocess.run(['systemctl', 'enable', 'knightinfotek-production'])
                print("   ✅ Service enabled and ready to start")
                print("   🚀 Start with: sudo systemctl start knightinfotek-production")
                print("   📊 Status: sudo systemctl status knightinfotek-production")
                
            else:
                print("   ⚠️ No permission to create systemd service file")
                print("   📝 Service file content:")
                print("   " + "="*50)
                print(service_content)
                print("   " + "="*50)
                print("   📁 Save this content to: /etc/systemd/system/knightinfotek-production.service")
                
        except Exception as e:
            print(f"   ❌ Failed to create service file: {e}")

def main():
    """Main deployment function"""
    try:
        deployer = ProductionDeployer()
        deployer.deploy()
        
        # Offer to create systemd service
        print("\n🔧 Would you like to create a systemd service for production deployment?")
        response = input("   (y/n): ").strip().lower()
        
        if response in ['y', 'yes']:
            deployer.create_service_file()
        
        print("\n🎉 Deployment completed successfully!")
        print("🚀 Your production system is ready to use!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Deployment interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Deployment failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
