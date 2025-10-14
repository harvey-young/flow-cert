from fastapi import APIRouter, Request, HTTPException, Response
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import logging
from .whatsapp_service import whatsapp_service
from .document_storage import document_storage

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/whatsapp", tags=["WhatsApp"])

class WebhookMessage(BaseModel):
    """Simplified model for incoming WhatsApp messages"""
    message_id: str
    from_phone: str
    message_type: str
    text_body: Optional[str] = None
    media_id: Optional[str] = None
    mime_type: Optional[str] = None
    filename: Optional[str] = None

@router.get("/webhook")
async def verify_webhook(request: Request):
    """
    Webhook verification endpoint for WhatsApp
    
    WhatsApp will call this endpoint with the following query parameters:
    - hub.mode: Should be "subscribe"
    - hub.verify_token: Should match your WHATSAPP_VERIFY_TOKEN
    - hub.challenge: A string to echo back
    
    This is required for webhook setup in Meta Developer Console.
    """
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")
    
    if mode == "subscribe" and token == whatsapp_service.config.verify_token:
        logger.info("Webhook verified successfully")
        return Response(content=challenge, media_type="text/plain")
    else:
        logger.warning("Webhook verification failed")
        raise HTTPException(status_code=403, detail="Verification failed")

@router.post("/webhook")
async def receive_webhook(request: Request):
    """
    Webhook endpoint for receiving WhatsApp messages
    
    This endpoint receives notifications from WhatsApp when:
    - A message is received
    - A message status changes
    - Other events occur
    
    For document attachments, this will:
    1. Download the document from WhatsApp
    2. Store it in the document storage
    3. Associate it with the worker who sent it
    """
    body = await request.body()
    signature = request.headers.get("X-Hub-Signature-256", "")
    
    if not whatsapp_service.verify_webhook_signature(body, signature):
        logger.warning("Invalid webhook signature")
        raise HTTPException(status_code=403, detail="Invalid signature")
    
    try:
        data = await request.json()
        
        if data.get("object") != "whatsapp_business_account":
            return {"status": "ignored"}
        
        entries = data.get("entry", [])
        
        for entry in entries:
            changes = entry.get("changes", [])
            
            for change in changes:
                value = change.get("value", {})
                
                if "messages" in value:
                    messages = value.get("messages", [])
                    
                    for message in messages:
                        await process_incoming_message(message)
        
        return {"status": "ok"}
        
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        return {"status": "error", "message": str(e)}

async def process_incoming_message(message: Dict[str, Any]):
    """
    Process an incoming WhatsApp message
    
    Args:
        message: Message data from WhatsApp webhook
    """
    message_id = message.get("id")
    from_phone = message.get("from")
    message_type = message.get("type")
    
    logger.info(f"Processing message {message_id} from {from_phone} of type {message_type}")
    
    try:
        await whatsapp_service.mark_message_as_read(message_id)
        
        if message_type == "document":
            await handle_document_message(message, from_phone)
        elif message_type == "image":
            await handle_image_message(message, from_phone)
        elif message_type == "text":
            await handle_text_message(message, from_phone)
        
    except Exception as e:
        logger.error(f"Error processing message {message_id}: {str(e)}")

async def handle_document_message(message: Dict[str, Any], from_phone: str):
    """
    Handle incoming document attachment
    
    Args:
        message: Message data containing document
        from_phone: Sender's phone number
    """
    document = message.get("document", {})
    media_id = document.get("id")
    filename = document.get("filename", "document")
    mime_type = document.get("mime_type")
    caption = document.get("caption", "")
    
    logger.info(f"Received document: {filename} from {from_phone}")
    
    try:
        file_content = await whatsapp_service.download_media(media_id)
        
        stored_doc = await document_storage.store_document(
            file_content=file_content,
            filename=filename,
            mime_type=mime_type,
            from_phone=from_phone,
            caption=caption,
            source="whatsapp"
        )
        
        logger.info(f"Document stored successfully: {stored_doc['id']}")
        
        await whatsapp_service.send_message(
            from_phone,
            f"✅ Document received: *{filename}*\n\n"
            f"Your document has been uploaded to the Flow Cert system.\n"
            f"Document ID: {stored_doc['id']}"
        )
        
    except Exception as e:
        logger.error(f"Error handling document: {str(e)}")
        await whatsapp_service.send_message(
            from_phone,
            f"❌ Error processing document: {filename}\n\n"
            f"Please try again or contact support."
        )

async def handle_image_message(message: Dict[str, Any], from_phone: str):
    """
    Handle incoming image attachment
    
    Args:
        message: Message data containing image
        from_phone: Sender's phone number
    """
    image = message.get("image", {})
    media_id = image.get("id")
    mime_type = image.get("mime_type", "image/jpeg")
    caption = image.get("caption", "")
    
    logger.info(f"Received image from {from_phone}")
    
    try:
        file_content = await whatsapp_service.download_media(media_id)
        
        filename = f"image_{media_id}.jpg"
        
        stored_doc = await document_storage.store_document(
            file_content=file_content,
            filename=filename,
            mime_type=mime_type,
            from_phone=from_phone,
            caption=caption,
            source="whatsapp"
        )
        
        logger.info(f"Image stored successfully: {stored_doc['id']}")
        
        await whatsapp_service.send_message(
            from_phone,
            f"✅ Image received\n\n"
            f"Your image has been uploaded to the Flow Cert system.\n"
            f"Document ID: {stored_doc['id']}"
        )
        
    except Exception as e:
        logger.error(f"Error handling image: {str(e)}")
        await whatsapp_service.send_message(
            from_phone,
            f"❌ Error processing image\n\n"
            f"Please try again or contact support."
        )

async def handle_text_message(message: Dict[str, Any], from_phone: str):
    """
    Handle incoming text message
    
    Args:
        message: Message data containing text
        from_phone: Sender's phone number
    """
    text = message.get("text", {}).get("body", "")
    
    logger.info(f"Received text message from {from_phone}: {text}")
    
    response_message = (
        "👋 Hello! This is the Flow Cert WhatsApp integration.\n\n"
        "To upload a document or certificate:\n"
        "📎 Simply send the file as an attachment\n\n"
        "For assistance, please contact your administrator."
    )
    
    await whatsapp_service.send_message(from_phone, response_message)
