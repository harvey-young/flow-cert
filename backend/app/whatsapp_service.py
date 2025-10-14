import httpx
import hmac
import hashlib
import logging
from typing import Optional, Dict, Any
from .config import whatsapp_config

logger = logging.getLogger(__name__)

class WhatsAppService:
    """
    Service for interacting with WhatsApp Business Cloud API
    
    This service handles:
    - Sending notification messages to workers
    - Receiving and processing incoming messages
    - Downloading and processing document attachments
    """
    
    def __init__(self):
        self.config = whatsapp_config
        self.client = httpx.AsyncClient()
    
    async def send_message(self, to_phone: str, message: str) -> Dict[str, Any]:
        """
        Send a text message via WhatsApp
        
        Args:
            to_phone: Recipient phone number in international format (e.g., +971501234567)
            message: Text message to send
            
        Returns:
            Dict containing the API response
            
        Raises:
            Exception: If WhatsApp is not configured or API call fails
        """
        if not self.config.is_configured():
            missing = self.config.get_missing_credentials()
            raise Exception(f"WhatsApp not configured. Missing: {', '.join(missing)}")
        
        clean_phone = to_phone.replace("+", "").replace("-", "").replace(" ", "")
        
        url = f"{self.config.api_base_url}/{self.config.phone_number_id}/messages"
        headers = {
            "Authorization": f"Bearer {self.config.access_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": clean_phone,
            "type": "text",
            "text": {
                "preview_url": False,
                "body": message
            }
        }
        
        try:
            response = await self.client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            logger.info(f"WhatsApp message sent successfully to {to_phone}")
            return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"Failed to send WhatsApp message: {e.response.text}")
            raise Exception(f"WhatsApp API error: {e.response.text}")
        except Exception as e:
            logger.error(f"Error sending WhatsApp message: {str(e)}")
            raise
    
    async def send_certification_reminder(self, worker_name: str, phone: str, 
                                         cert_type: str, expiry_date: str) -> Dict[str, Any]:
        """
        Send a certification expiry reminder
        
        Args:
            worker_name: Name of the worker
            phone: Worker's phone number
            cert_type: Type of certification
            expiry_date: Expiry date of the certification
            
        Returns:
            Dict containing the API response
        """
        message = (
            f"🔔 *Certification Reminder*\n\n"
            f"Hello {worker_name},\n\n"
            f"Your *{cert_type}* certification is expiring on *{expiry_date}*.\n\n"
            f"Please ensure you renew it before the expiry date to maintain compliance.\n\n"
            f"If you have already renewed, please upload your new certificate to the system."
        )
        return await self.send_message(phone, message)
    
    async def send_training_reminder(self, worker_name: str, phone: str,
                                    training_title: str, scheduled_date: str) -> Dict[str, Any]:
        """
        Send a training session reminder
        
        Args:
            worker_name: Name of the worker
            phone: Worker's phone number
            training_title: Title of the training
            scheduled_date: Date of the training session
            
        Returns:
            Dict containing the API response
        """
        message = (
            f"📚 *Training Reminder*\n\n"
            f"Hello {worker_name},\n\n"
            f"You have a scheduled training session:\n"
            f"*{training_title}*\n\n"
            f"Date: *{scheduled_date}*\n\n"
            f"Please make sure to attend the training session."
        )
        return await self.send_message(phone, message)
    
    async def download_media(self, media_id: str) -> bytes:
        """
        Download media file from WhatsApp
        
        Args:
            media_id: The media ID from WhatsApp message
            
        Returns:
            bytes: The media file content
            
        Raises:
            Exception: If download fails
        """
        if not self.config.is_configured():
            raise Exception("WhatsApp not configured")
        
        url = f"{self.config.api_base_url}/{media_id}"
        headers = {
            "Authorization": f"Bearer {self.config.access_token}"
        }
        
        try:
            response = await self.client.get(url, headers=headers)
            response.raise_for_status()
            media_info = response.json()
            
            download_url = media_info.get("url")
            if not download_url:
                raise Exception("No download URL in response")
            
            download_response = await self.client.get(download_url, headers=headers)
            download_response.raise_for_status()
            
            logger.info(f"Media downloaded successfully: {media_id}")
            return download_response.content
            
        except Exception as e:
            logger.error(f"Error downloading media: {str(e)}")
            raise
    
    def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        """
        Verify webhook signature from WhatsApp
        
        Args:
            payload: Raw request body as bytes
            signature: X-Hub-Signature-256 header value
            
        Returns:
            bool: True if signature is valid
        """
        if not self.config.app_secret:
            logger.warning("App secret not configured, skipping signature verification")
            return True
        
        expected_signature = hmac.new(
            self.config.app_secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        signature = signature.replace("sha256=", "")
        
        return hmac.compare_digest(expected_signature, signature)
    
    async def mark_message_as_read(self, message_id: str) -> Dict[str, Any]:
        """
        Mark a message as read
        
        Args:
            message_id: The WhatsApp message ID
            
        Returns:
            Dict containing the API response
        """
        if not self.config.is_configured():
            raise Exception("WhatsApp not configured")
        
        url = f"{self.config.api_base_url}/{self.config.phone_number_id}/messages"
        headers = {
            "Authorization": f"Bearer {self.config.access_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id
        }
        
        try:
            response = await self.client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error marking message as read: {str(e)}")
            raise

whatsapp_service = WhatsAppService()
