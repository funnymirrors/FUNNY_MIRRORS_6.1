# Customer Onboarding Automation System
# Complete workflow automation for new hosting customers

import json
import smtplib
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart

class CustomerOnboardingSystem:
    """
    Automated customer onboarding workflow for hosting services
    """
    
    def __init__(self):
        self.onboarding_steps = {
            "account_creation": {
                "order": 1,
                "title": "Account Creation & Setup",
                "duration_hours": 2,
                "automated": True,
                "dependencies": []
            },
            "payment_setup": {
                "order": 2,
                "title": "Payment Method Configuration",
                "duration_hours": 1,
                "automated": True,
                "dependencies": ["account_creation"]
            },
            "domain_verification": {
                "order": 3,
                "title": "Domain Verification & DNS Setup",
                "duration_hours": 4,
                "automated": False,
                "dependencies": ["payment_setup"]
            },
            "server_provisioning": {
                "order": 4,
                "title": "Server Resources Allocation",
                "duration_hours": 1,
                "automated": True,
                "dependencies": ["domain_verification"]
            },
            "wordpress_installation": {
                "order": 5,
                "title": "WordPress Installation & Configuration",
                "duration_hours": 2,
                "automated": True,
                "dependencies": ["server_provisioning"]
            },
            "ssl_deployment": {
                "order": 6,
                "title": "SSL Certificate Installation",
                "duration_hours": 1,
                "automated": True,
                "dependencies": ["wordpress_installation"]
            },
            "email_setup": {
                "order": 7,
                "title": "Professional Email Configuration",
                "duration_hours": 2,
                "automated": True,
                "dependencies": ["ssl_deployment"]
            },
            "backup_initialization": {
                "order": 8,
                "title": "Backup System Setup",
                "duration_hours": 1,
                "automated": True,
                "dependencies": ["email_setup"]
            },
            "performance_optimization": {
                "order": 9,
                "title": "Performance Optimization & Testing",
                "duration_hours": 2,
                "automated": True,
                "dependencies": ["backup_initialization"]
            },
            "customer_welcome": {
                "order": 10,
                "title": "Welcome Call & Training",
                "duration_hours": 1,
                "automated": False,
                "dependencies": ["performance_optimization"]
            }
        }
        
        self.email_templates = {
            "welcome": self._get_welcome_email_template(),
            "setup_complete": self._get_setup_complete_template(),
            "payment_confirmed": self._get_payment_confirmed_template(),
            "migration_ready": self._get_migration_ready_template(),
            "onboarding_complete": self._get_onboarding_complete_template()
        }
    
    def create_customer_record(self, customer_data: Dict) -> Dict:
        """
        Create a new customer record with onboarding tracking
        """
        customer = {
            "customer_id": f"FM-{datetime.now().strftime('%Y%m%d')}-{customer_data.get('email', 'unknown').split('@')[0][:6].upper()}",
            "created_date": datetime.now().isoformat(),
            "personal_info": {
                "name": customer_data.get("name"),
                "email": customer_data.get("email"),
                "phone": customer_data.get("phone"),
                "company": customer_data.get("company", "")
            },
            "hosting_details": {
                "package": customer_data.get("package"),
                "billing_cycle": customer_data.get("billing_cycle", "monthly"),
                "payment_method": customer_data.get("payment_method", "card"),
                "domain": customer_data.get("domain"),
                "addons": customer_data.get("addons", [])
            },
            "onboarding_status": {
                "current_step": "account_creation",
                "progress_percentage": 0,
                "estimated_completion": self._calculate_completion_time(),
                "completed_steps": [],
                "pending_steps": list(self.onboarding_steps.keys())
            },
            "communication_log": [],
            "support_tickets": [],
            "billing_history": [],
            "technical_info": {
                "server_ip": None,
                "database_info": None,
                "ftp_credentials": None,
                "ssl_status": "pending"
            }
        }
        
        # Send welcome email
        self._send_welcome_email(customer)
        
        return customer
    
    def advance_onboarding_step(self, customer_id: str, step: str, success: bool = True, notes: str = "") -> Dict:
        """
        Mark an onboarding step as complete and advance to next step
        """
        # Load customer record (in real implementation, this would be from database)
        customer = self._load_customer_record(customer_id)
        
        if step not in self.onboarding_steps:
            raise ValueError(f"Invalid onboarding step: {step}")
        
        if success:
            # Mark step as completed
            customer["onboarding_status"]["completed_steps"].append(step)
            customer["onboarding_status"]["pending_steps"].remove(step)
            
            # Update progress percentage
            completed_count = len(customer["onboarding_status"]["completed_steps"])
            total_steps = len(self.onboarding_steps)
            customer["onboarding_status"]["progress_percentage"] = (completed_count / total_steps) * 100
            
            # Determine next step
            next_step = self._get_next_step(customer["onboarding_status"]["completed_steps"])
            customer["onboarding_status"]["current_step"] = next_step
            
            # Log the completion
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "action": f"Completed onboarding step: {step}",
                "details": notes,
                "automated": self.onboarding_steps[step]["automated"]
            }
            customer["communication_log"].append(log_entry)
            
            # Send appropriate notifications
            self._send_step_completion_notification(customer, step)
            
            # If all steps complete, finalize onboarding
            if not customer["onboarding_status"]["pending_steps"]:
                self._complete_onboarding(customer)
        
        else:
            # Handle step failure
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "action": f"Failed onboarding step: {step}",
                "details": notes,
                "requires_attention": True
            }
            customer["communication_log"].append(log_entry)
            
            # Create support ticket for manual intervention
            self._create_support_ticket(customer, f"Onboarding step failed: {step}", notes)
        
        return customer
    
    def get_onboarding_status(self, customer_id: str) -> Dict:
        """
        Get current onboarding status for a customer
        """
        customer = self._load_customer_record(customer_id)
        
        status = {
            "customer_id": customer_id,
            "customer_name": customer["personal_info"]["name"],
            "package": customer["hosting_details"]["package"],
            "progress_percentage": customer["onboarding_status"]["progress_percentage"],
            "current_step": customer["onboarding_status"]["current_step"],
            "estimated_completion": customer["onboarding_status"]["estimated_completion"],
            "completed_steps": len(customer["onboarding_status"]["completed_steps"]),
            "total_steps": len(self.onboarding_steps),
            "next_actions": self._get_next_actions(customer),
            "recent_activity": customer["communication_log"][-5:] if customer["communication_log"] else []
        }
        
        return status
    
    def generate_onboarding_timeline(self, customer_id: str) -> str:
        """
        Generate a visual timeline of the onboarding process
        """
        customer = self._load_customer_record(customer_id)
        completed_steps = customer["onboarding_status"]["completed_steps"]
        current_step = customer["onboarding_status"]["current_step"]
        
        timeline = f"""
🎯 ONBOARDING TIMELINE - {customer["personal_info"]["name"]}
Customer ID: {customer_id}
Package: {customer["hosting_details"]["package"].title()}
Progress: {customer["onboarding_status"]["progress_percentage"]:.1f}% Complete

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

"""
        
        for step_key, step_info in sorted(self.onboarding_steps.items(), key=lambda x: x[1]["order"]):
            status_icon = "✅" if step_key in completed_steps else "🔄" if step_key == current_step else "⏳"
            automation_icon = "🤖" if step_info["automated"] else "👨‍💻"
            
            timeline += f"{status_icon} {automation_icon} {step_info['title']}\n"
            
            if step_key in completed_steps:
                # Find completion time from logs
                for log in customer["communication_log"]:
                    if f"Completed onboarding step: {step_key}" in log["action"]:
                        completion_time = datetime.fromisoformat(log["timestamp"]).strftime("%m/%d %H:%M")
                        timeline += f"    └── Completed: {completion_time}\n"
                        break
            elif step_key == current_step:
                timeline += f"    └── In Progress... (Est. {step_info['duration_hours']}hrs)\n"
            else:
                timeline += f"    └── Pending (Est. {step_info['duration_hours']}hrs)\n"
            
            timeline += "\n"
        
        timeline += f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📞 NEXT STEPS:
"""
        
        next_actions = self._get_next_actions(customer)
        for action in next_actions:
            timeline += f"├── {action}\n"
        
        timeline += f"""
📧 Contact: hosting@funnymirrors.org
🎧 Support: Available 24/7 for any questions

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        return timeline
    
    def _calculate_completion_time(self) -> str:
        """
        Calculate estimated completion time based on step durations
        """
        total_hours = sum(step["duration_hours"] for step in self.onboarding_steps.values())
        # Assume work happens during business hours (8 hours/day)
        business_days = total_hours / 8
        completion_date = datetime.now() + timedelta(days=business_days)
        return completion_date.isoformat()
    
    def _get_next_step(self, completed_steps: List[str]) -> Optional[str]:
        """
        Determine the next step in the onboarding process
        """
        for step_key, step_info in sorted(self.onboarding_steps.items(), key=lambda x: x[1]["order"]):
            if step_key not in completed_steps:
                # Check if dependencies are met
                dependencies_met = all(dep in completed_steps for dep in step_info["dependencies"])
                if dependencies_met:
                    return step_key
        return None
    
    def _get_next_actions(self, customer: Dict) -> List[str]:
        """
        Get list of next actions needed for this customer
        """
        actions = []
        current_step = customer["onboarding_status"]["current_step"]
        
        if current_step:
            step_info = self.onboarding_steps[current_step]
            if step_info["automated"]:
                actions.append(f"System will automatically complete: {step_info['title']}")
            else:
                actions.append(f"Manual action required: {step_info['title']}")
        
        # Check for any issues or tickets
        open_tickets = [ticket for ticket in customer.get("support_tickets", []) if ticket.get("status") == "open"]
        if open_tickets:
            actions.append(f"Resolve {len(open_tickets)} open support ticket(s)")
        
        # Check payment status
        if not customer.get("billing_history"):
            actions.append("First payment confirmation pending")
        
        return actions
    
    def _send_welcome_email(self, customer: Dict):
        """
        Send welcome email to new customer
        """
        # In real implementation, this would send actual email
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": "Welcome email sent",
            "details": f"Sent to {customer['personal_info']['email']}",
            "automated": True
        }
        customer["communication_log"].append(log_entry)
    
    def _send_step_completion_notification(self, customer: Dict, step: str):
        """
        Send notification when a step is completed
        """
        step_info = self.onboarding_steps[step]
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": f"Step completion notification sent: {step}",
            "details": f"Notified customer that {step_info['title']} is complete",
            "automated": True
        }
        customer["communication_log"].append(log_entry)
    
    def _complete_onboarding(self, customer: Dict):
        """
        Finalize the onboarding process
        """
        customer["onboarding_status"]["current_step"] = "completed"
        customer["onboarding_status"]["completion_date"] = datetime.now().isoformat()
        customer["onboarding_status"]["progress_percentage"] = 100
        
        # Send completion email and schedule welcome call
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": "Onboarding completed successfully",
            "details": "All steps completed, welcome call scheduled",
            "automated": False
        }
        customer["communication_log"].append(log_entry)
    
    def _create_support_ticket(self, customer: Dict, subject: str, description: str):
        """
        Create a support ticket for manual intervention
        """
        ticket = {
            "ticket_id": f"TKT-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "created": datetime.now().isoformat(),
            "subject": subject,
            "description": description,
            "status": "open",
            "priority": "high",
            "category": "onboarding"
        }
        customer["support_tickets"].append(ticket)
    
    def _load_customer_record(self, customer_id: str) -> Dict:
        """
        Load customer record from database (mock implementation)
        """
        # In real implementation, this would load from database
        # For now, return a sample customer record
        return {
            "customer_id": customer_id,
            "personal_info": {"name": "Sample Customer", "email": "customer@example.com"},
            "hosting_details": {"package": "business"},
            "onboarding_status": {
                "current_step": "wordpress_installation",
                "progress_percentage": 50,
                "completed_steps": ["account_creation", "payment_setup", "domain_verification", "server_provisioning"],
                "pending_steps": ["wordpress_installation", "ssl_deployment", "email_setup", "backup_initialization", "performance_optimization", "customer_welcome"]
            },
            "communication_log": []
        }
    
    def _get_welcome_email_template(self) -> str:
        return """
Welcome to Funny Mirrors Hosting! 🎉

Your hosting journey begins now. We'll have you up and running in no time!

Your onboarding specialist will be in touch within 4 hours.

Best regards,
The Funny Mirrors Team
        """
    
    def _get_setup_complete_template(self) -> str:
        return "Your hosting setup is complete! Welcome to the Funny Mirrors family."
    
    def _get_payment_confirmed_template(self) -> str:
        return "Payment confirmed! Your hosting account is now active."
    
    def _get_migration_ready_template(self) -> str:
        return "We're ready to migrate your website. No downtime expected!"
    
    def _get_onboarding_complete_template(self) -> str:
        return "Onboarding complete! Your website is live and optimized."

# Example usage
if __name__ == "__main__":
    # Initialize onboarding system
    onboarding = CustomerOnboardingSystem()
    
    # Create new customer
    customer_data = {
        "name": "John's E-commerce Store",
        "email": "john@johnsstore.com",
        "phone": "555-0123",
        "package": "business",
        "billing_cycle": "annual",
        "payment_method": "xrp",
        "domain": "johnsstore.com"
    }
    
    customer = onboarding.create_customer_record(customer_data)
    customer_id = customer["customer_id"]
    
    print(f"Created customer: {customer_id}")
    print("\n" + "="*60)
    print(onboarding.generate_onboarding_timeline(customer_id))
    
    # Simulate completing some steps
    print("\n=== ADVANCING THROUGH STEPS ===")
    onboarding.advance_onboarding_step(customer_id, "account_creation", True, "Automated account setup completed")
    onboarding.advance_onboarding_step(customer_id, "payment_setup", True, "XRP payment method configured")
    
    print(onboarding.generate_onboarding_timeline(customer_id))
