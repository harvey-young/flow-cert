import os
from typing import Optional

class WhatsAppConfig:
    """
    WhatsApp Business API Configuration
    
    To use this integration, you need to:
    1. Create a Meta (Facebook) Developer Account at https://developers.facebook.com
    2. Create a WhatsApp Business App
    3. Get your credentials from the WhatsApp Business API Dashboard
    
    Required Environment Variables:
    - WHATSAPP_ACCESS_TOKEN: Your WhatsApp Business API access token (permanent token)
    - WHATSAPP_PHONE_NUMBER_ID: Your WhatsApp Business phone number ID
    - WHATSAPP_BUSINESS_ACCOUNT_ID: Your WhatsApp Business Account ID
    - WHATSAPP_VERIFY_TOKEN: A verification token you create for webhook validation (can be any string)
    - WHATSAPP_APP_SECRET: Your WhatsApp App Secret for webhook signature verification
    
    How to get these credentials:
    1. Go to https://developers.facebook.com/apps
    2. Select your WhatsApp Business App
    3. In the left sidebar, navigate to "WhatsApp" > "API Setup"
    4. You'll find:
       - Phone Number ID: Listed under "Phone number ID"
       - Access Token: Click "Generate Token" (make it permanent in production)
       - Business Account ID: In the app settings
    5. For App Secret: Go to Settings > Basic > App Secret
    6. For Verify Token: Create your own secure random string
    
    Optional Configuration:
    - WHATSAPP_API_VERSION: API version (default: v21.0)
    """
    
    def __init__(self):
        self.access_token: Optional[str] = os.getenv("WHATSAPP_ACCESS_TOKEN")
        self.phone_number_id: Optional[str] = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
        self.business_account_id: Optional[str] = os.getenv("WHATSAPP_BUSINESS_ACCOUNT_ID")
        self.verify_token: Optional[str] = os.getenv("WHATSAPP_VERIFY_TOKEN")
        self.app_secret: Optional[str] = os.getenv("WHATSAPP_APP_SECRET")
        self.api_version: str = os.getenv("WHATSAPP_API_VERSION", "v21.0")
        self.api_base_url: str = f"https://graph.facebook.com/{self.api_version}"
    
    def is_configured(self) -> bool:
        """Check if all required WhatsApp credentials are configured"""
        return all([
            self.access_token,
            self.phone_number_id,
            self.business_account_id,
            self.verify_token,
            self.app_secret
        ])
    
    def get_missing_credentials(self) -> list[str]:
        """Return list of missing credential names"""
        missing = []
        if not self.access_token:
            missing.append("WHATSAPP_ACCESS_TOKEN")
        if not self.phone_number_id:
            missing.append("WHATSAPP_PHONE_NUMBER_ID")
        if not self.business_account_id:
            missing.append("WHATSAPP_BUSINESS_ACCOUNT_ID")
        if not self.verify_token:
            missing.append("WHATSAPP_VERIFY_TOKEN")
        if not self.app_secret:
            missing.append("WHATSAPP_APP_SECRET")
        return missing

whatsapp_config = WhatsAppConfig()
