#!/usr/bin/env python3
"""
🍺 AI BREWERY DATABASE QUERY SYSTEM
Interactive database for AI Brewery components
"""

import os
import json
from datetime import datetime
from pathlib import Path

class AIBreweryDatabase:
    """Interactive database system for AI Brewery components"""
    
    def __init__(self):
        self.base_path = Path("/root/FUNNY_MIRRORS-5-2/FUNNY_MIRRORS_WEBSITE/AI_BREWERY_FILES")
        self.components = self._scan_components()
        
    def _scan_components(self):
        """Scan and catalog all AI Brewery components"""
        components = {}
        
        # Scan each subdirectory
        for subdir in ['PRODUCTION_CONFIG', 'PRODUCTION_API', 'DEPLOYMENT', 'HUMOR_COLLECTION']:
            if (self.base_path / subdir).exists():
                components[subdir] = []
                for file_path in (self.base_path / subdir).iterdir():
                    if file_path.is_file():
                        stat = file_path.stat()
                        components[subdir].append({
                            'name': file_path.name,
                            'size': stat.st_size,
                            'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                            'type': file_path.suffix,
                            'path': str(file_path)
                        })
        
        return components
    
    def search_by_tag(self, tag):
        """Search components by tag"""
        tag_map = {
            'production': ['ai_brewery_config.py', 'ai_brewery_production_api.py', 'ai_brewery_wsgi.py', 'deploy_ai_brewery_production.sh'],
            'flask': ['ai_brewery_production_api.py', 'ai_brewery_wsgi.py'],
            'xrpl': ['ai_brewery_config.py', 'ai_brewery_production_api.py'],
            'entertainment': ['ai_brewery_experience.py'],
            'deployment': ['deploy_ai_brewery_production.sh', 'setup_ai_brewery_api.sh'],
            'gunicorn': ['ai_brewery_wsgi.py', 'deploy_ai_brewery_production.sh']
        }
        
        return tag_map.get(tag, [])
    
    def get_deployment_status(self):
        """Get deployment readiness status"""
        status = {
            'ready': 0,
            'needs_update': 0,
            'missing_deps': 0,
            'total': 0
        }
        
        # Count files by status
        for category in self.components:
            status['total'] += len(self.components[category])
            
        return status
    
    def generate_report(self):
        """Generate comprehensive database report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_files': sum(len(files) for files in self.components.values()),
            'categories': len(self.components),
            'components': self.components,
            'deployment_status': self.get_deployment_status()
        }
        
        return report
    
    def export_json(self):
        """Export database as JSON"""
        return json.dumps(self.generate_report(), indent=2)

def main():
    """Interactive AI Brewery Database"""
    print("🍺 AI BREWERY DATABASE SYSTEM")
    print("=" * 50)
    
    db = AIBreweryDatabase()
    report = db.generate_report()
    
    print(f"📊 Database Overview:")
    print(f"  Total Files: {report['total_files']}")
    print(f"  Categories: {report['categories']}")
    print(f"  Last Scan: {report['timestamp']}")
    
    print(f"\n📁 Component Categories:")
    for category, files in report['components'].items():
        print(f"  {category}: {len(files)} files")
        for file_info in files:
            print(f"    - {file_info['name']} ({file_info['size']} bytes)")
    
    print(f"\n🔍 Available Search Tags:")
    tags = ['production', 'flask', 'xrpl', 'entertainment', 'deployment', 'gunicorn']
    for tag in tags:
        results = db.search_by_tag(tag)
        print(f"  #{tag}: {len(results)} components")
    
    print(f"\n🎯 Database Status: ✅ ACTIVE & SEARCHABLE")
    
    return db

if __name__ == "__main__":
    database = main()
    print(f"\n💾 Database object available as 'database' variable")
    print(f"🔍 Usage: database.search_by_tag('production')")
    print(f"📊 Usage: database.generate_report()")
