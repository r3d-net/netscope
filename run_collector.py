#!/usr/bin/env python3
"""
Standalone NetScope Collector
Run this script outside Docker to collect system and network metrics directly from the host.
"""

import os
import sys
import logging
from pathlib import Path

# Set environment variables for the collector
os.environ['API_URL'] = 'http://localhost:5000/api'
os.environ['COLLECTION_INTERVAL'] = '30'
os.environ['NETWORK_RANGE'] = '192.168.11.0/24'

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('collector.log')
    ]
)

def main():
    try:
        from collector.collector_standalone import StandaloneCollector
        
        logging.info("Starting NetScope Collector (standalone mode)")
        logging.info(f"API URL: {os.environ.get('API_URL')}")
        logging.info(f"Collection interval: {os.environ.get('COLLECTION_INTERVAL')} seconds")
        
        # Create collector instance
        collector = StandaloneCollector()
        
        # Start collection
        collector.collect_and_send()
        
    except ImportError as e:
        logging.error(f"Failed to import collector module: {e}")
        logging.error("Make sure you have installed the required dependencies:")
        logging.error("pip install -r collector/requirements.txt")
        return 1
    except Exception as e:
        logging.error(f"Error running collector: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
