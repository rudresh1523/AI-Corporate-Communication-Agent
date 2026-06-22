"""
Company Service - Manages company data, employee lookups, and routing
Provides context-aware information for AI responses
"""
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class CompanyService:
    def __init__(self):
        self.company_data = self._load_company_data()

    def _load_company_data(self) -> Dict:
        """Load company data from JSON file"""
        try:
            # Try multiple paths to find company_data.json
            possible_paths = [
                Path(__file__).parent.parent / "data" / "company_data.json",
                Path("backend") / "data" / "company_data.json",
                Path("data") / "company_data.json",
            ]

            for path in possible_paths:
                if path.exists():
                    with open(path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        print(f"[OK] Company data loaded from {path}")
                        return data

            print("[WARN] company_data.json not found, using empty dataset")
            return {"company": {}, "employees": [], "clients": [], "departments": {}, "faq": {}}
        except Exception as e:
            print(f"[ERROR] Failed to load company data: {e}")
            return {"company": {}, "employees": [], "clients": [], "departments": {}, "faq": {}}

    # ==================== COMPANY QUERIES ====================
    def get_company_info(self) -> Dict:
        """Get basic company information"""
        return self.company_data.get("company", {})

    def get_company_name(self) -> str:
        """Get company name"""
        return self.company_data.get("company", {}).get("name", "Our Company")

    def get_support_email(self) -> str:
        """Get support email"""
        return self.company_data.get("company", {}).get("email", "support@company.com")

    def get_support_phone(self) -> str:
        """Get support phone"""
        return self.company_data.get("company", {}).get("phone", "+1-800-SUPPORT")

    # ==================== EMPLOYEE QUERIES ====================
    def get_employee_by_role(self, role: str) -> Optional[Dict]:
        """Find employee by role"""
        employees = self.company_data.get("employees", [])
        role_lower = role.lower()
        for emp in employees:
            if role_lower in emp.get("role", "").lower() or role_lower in emp.get("title", "").lower():
                return emp
        return None

    def get_employees_by_department(self, department: str) -> List[Dict]:
        """Get all employees in a department"""
        employees = self.company_data.get("employees", [])
        dept_upper = department.upper()
        return [emp for emp in employees if emp.get("department") == dept_upper and emp.get("status") == "active"]

    def get_department_info(self, department: str) -> Optional[Dict]:
        """Get department information"""
        departments = self.company_data.get("departments", {})
        dept_upper = department.upper()
        return departments.get(dept_upper)

    def find_employee_by_name(self, name: str) -> Optional[Dict]:
        """Find employee by name"""
        employees = self.company_data.get("employees", [])
        name_lower = name.lower()
        for emp in employees:
            if name_lower in emp.get("name", "").lower():
                return emp
        return None

    # ==================== CLIENT QUERIES ====================
    def get_all_clients(self) -> List[Dict]:
        """Get all active clients"""
        clients = self.company_data.get("clients", [])
        return [c for c in clients if c.get("status") == "active"]

    def find_client_by_name(self, company_name: str) -> Optional[Dict]:
        """Find client by company name"""
        clients = self.company_data.get("clients", [])
        name_lower = company_name.lower()
        for client in clients:
            if name_lower in client.get("company_name", "").lower():
                return client
        return None

    def get_client_support_contact(self, client_id: str) -> Optional[Dict]:
        """Get support contact for a client"""
        clients = self.company_data.get("clients", [])
        for client in clients:
            if client.get("id") == client_id:
                emp_id = client.get("account_manager_id")
                return self.get_employee_by_id(emp_id)
        return None

    def get_employee_by_id(self, emp_id: str) -> Optional[Dict]:
        """Get employee by ID"""
        employees = self.company_data.get("employees", [])
        for emp in employees:
            if emp.get("id") == emp_id:
                return emp
        return None

    # ==================== FAQ QUERIES ====================
    def search_faq(self, category: str, keyword: str = None) -> List[Dict]:
        """Search FAQ by category and optional keyword"""
        faqs = self.company_data.get("faq", {})
        category_faqs = faqs.get(category, [])

        if keyword:
            keyword_lower = keyword.lower()
            return [
                faq for faq in category_faqs
                if keyword_lower in faq.get("question", "").lower() or keyword_lower in faq.get("answer", "").lower()
            ]
        return category_faqs

    def get_faq_answer(self, category: str, question_index: int) -> Optional[str]:
        """Get specific FAQ answer"""
        faqs = self.company_data.get("faq", {})
        category_faqs = faqs.get(category, [])
        if 0 <= question_index < len(category_faqs):
            return category_faqs[question_index].get("answer")
        return None

    # ==================== ROUTING & INTENT MATCHING ====================
    def detect_routing_category(self, message: str) -> str:
        """Detect routing category from message keywords"""
        message_lower = message.lower()
        routing_rules = self.company_data.get("routing_rules", {})

        for category, keywords in routing_rules.items():
            if any(keyword in message_lower for keyword in keywords):
                return category.replace("_keywords", "")

        return "general"

    def get_routing_info(self, category: str) -> Optional[Dict]:
        """Get routing information for a category"""
        departments = self.company_data.get("departments", {})

        category_mapping = {
            "hr": "HR",
            "support": "SUPPORT",
            "billing": "FINANCE",
            "sales": "SALES",
            "technical": "PRODUCT"
        }

        dept_key = category_mapping.get(category.lower())
        if dept_key:
            return departments.get(dept_key)
        return None

    # ==================== CONTEXT GENERATION ====================
    def get_company_context(self) -> str:
        """Generate company context string for AI prompts"""
        company = self.get_company_info()
        context = f"""
Company: {company.get('name', 'Our Company')}
Industry: {company.get('industry', 'Enterprise Solutions')}
Website: {company.get('website', '')}
Support Email: {company.get('email', '')}
Support Phone: {company.get('phone', '')}
Tagline: {company.get('tagline', '')}
"""
        return context.strip()

    def get_employee_directory(self, department: str = None) -> str:
        """Generate employee directory for context"""
        if department:
            employees = self.get_employees_by_department(department)
        else:
            employees = self.company_data.get("employees", [])

        if not employees:
            return "No employees found"

        directory = "Employee Directory:\n"
        for emp in employees:
            if emp.get("status") == "active":
                directory += f"• {emp.get('name')} - {emp.get('title')} ({emp.get('email')})\n"

        return directory.strip()

    # ==================== GREETING & GENERAL QUERIES ====================
    def is_greeting(self, message: str) -> bool:
        """Check if message is a greeting"""
        greetings = ["hello", "hi", "hey", "good morning", "good afternoon", "good evening", "greetings"]
        message_lower = message.lower().strip()
        return any(greeting in message_lower for greeting in greetings)

    def generate_greeting_response(self, message: str = None) -> str:
        """Generate a professional greeting response"""
        company_name = self.get_company_name()
        responses = [
            f"Hello! Welcome to {company_name}. How can I assist you today?",
            f"Hi there! Thanks for reaching out to {company_name}. What can I help you with?",
            f"Good day! I'm here to help you with {company_name} services. What do you need?",
            f"Welcome to {company_name}! How may I be of service?",
        ]
        import random
        return random.choice(responses)

    # ==================== HR QUERIES ====================
    def is_hr_query(self, message: str) -> bool:
        """Check if message is HR-related"""
        hr_keywords = self.company_data.get("routing_rules", {}).get("hr_keywords", [])
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in hr_keywords)

    def handle_hr_query(self, message: str) -> Dict:
        """Handle HR-related queries"""
        hr_manager = self.get_employee_by_role("HR Manager")
        hr_dept = self.get_department_info("HR")

        # Search HR FAQ
        faqs = self.search_faq("hr", message)

        response = {
            "department": "HR",
            "status": "routed_to_hr",
            "contact": {
                "name": hr_manager.get("name") if hr_manager else "HR Department",
                "email": hr_manager.get("email") if hr_manager else hr_dept.get("email") if hr_dept else "hr@company.com",
                "phone": hr_manager.get("phone") if hr_manager else hr_dept.get("phone") if hr_dept else "+1-800-HR",
            },
            "faq_results": faqs[:3] if faqs else [],
            "recommendation": "Our HR team will be happy to help. Please contact them at the provided details."
        }
        return response

    # ==================== SUPPORT QUERIES ====================
    def is_support_query(self, message: str) -> bool:
        """Check if message is a support request"""
        support_keywords = self.company_data.get("routing_rules", {}).get("support_keywords", [])
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in support_keywords)

    def handle_support_query(self, message: str) -> Dict:
        """Handle support queries"""
        support_lead = self.get_employee_by_role("Support Lead")
        support_dept = self.get_department_info("SUPPORT")

        # Search support FAQ
        faqs = self.search_faq("technical", message)

        response = {
            "department": "SUPPORT",
            "status": "routed_to_support",
            "contact": {
                "name": support_lead.get("name") if support_lead else "Support Team",
                "email": support_lead.get("email") if support_lead else support_dept.get("email") if support_dept else "support@company.com",
                "phone": support_lead.get("phone") if support_lead else support_dept.get("phone") if support_dept else "+1-800-SUPPORT",
            },
            "faq_results": faqs[:3] if faqs else [],
            "recommendation": "Our support team is available to assist you. Please reach out using the contact details above."
        }
        return response

    # ==================== BILLING/REFUND QUERIES ====================
    def is_billing_query(self, message: str) -> bool:
        """Check if message is billing-related"""
        billing_keywords = self.company_data.get("routing_rules", {}).get("billing_keywords", [])
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in billing_keywords)

    def handle_billing_query(self, message: str) -> Dict:
        """Handle billing queries"""
        finance_manager = self.get_employee_by_role("Finance Manager")
        finance_dept = self.get_department_info("FINANCE")

        # Search billing FAQ
        faqs = self.search_faq("billing", message)

        response = {
            "department": "FINANCE",
            "status": "routed_to_finance",
            "contact": {
                "name": finance_manager.get("name") if finance_manager else "Finance Team",
                "email": finance_manager.get("email") if finance_manager else finance_dept.get("email") if finance_dept else "billing@company.com",
                "phone": finance_manager.get("phone") if finance_manager else finance_dept.get("phone") if finance_dept else "+1-800-BILLING",
            },
            "faq_results": faqs[:3] if faqs else [],
            "recommendation": "Our finance team will assist with your billing inquiry. Contact them at the provided information."
        }
        return response

    # ==================== NEW: EMPLOYEE MANAGEMENT ====================
    def get_all_employees(self) -> List[Dict]:
        """Get all employees"""
        return self.company_data.get("employees", [])

    def get_employee_by_id(self, employee_id: str) -> Optional[Dict]:
        """Find employee by ID"""
        employees = self.company_data.get("employees", [])
        for emp in employees:
            if emp.get("id") == employee_id:
                return emp
        return None

    def get_employees_by_department(self, department: str) -> List[Dict]:
        """Get all employees in a department"""
        employees = self.company_data.get("employees", [])
        dept_employees = [emp for emp in employees if emp.get("department") == department]
        return dept_employees

    def get_all_departments(self) -> List[Dict]:
        """Get all departments with details"""
        departments = self.company_data.get("departments", {})
        dept_list = []
        for dept_id, dept_info in departments.items():
            dept_data = {
                "id": dept_id,
                **dept_info
            }
            dept_list.append(dept_data)
        return dept_list

    def get_department_info(self, department_id: str) -> Optional[Dict]:
        """Get department information"""
        departments = self.company_data.get("departments", {})
        if department_id in departments:
            return {
                "id": department_id,
                **departments[department_id]
            }
        return None

    def get_employees_by_manager(self, manager_id: str) -> List[Dict]:
        """Get all employees managed by a specific manager"""
        employees = self.company_data.get("employees", [])
        team = [emp for emp in employees if emp.get("manager_id") == manager_id]
        return team

    def is_manager(self, employee_id: str) -> bool:
        """Check if an employee is a manager"""
        emp = self.get_employee_by_id(employee_id)
        return emp.get("is_manager", False) if emp else False

    def get_manager_of_employee(self, employee_id: str) -> Optional[Dict]:
        """Get the manager of an employee"""
        emp = self.get_employee_by_id(employee_id)
        if emp and emp.get("manager_id"):
            return self.get_employee_by_id(emp.get("manager_id"))
        return None


# Global company service instance
_company_service = None


def get_company_service() -> CompanyService:
    """Get or create company service instance"""
    global _company_service
    if _company_service is None:
        _company_service = CompanyService()
    return _company_service
