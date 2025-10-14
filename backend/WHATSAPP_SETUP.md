# WhatsApp Business Integration Setup Guide

This guide will walk you through setting up WhatsApp Business API integration for the Flow Cert system.

## Overview

The WhatsApp integration enables:
- **Automated Notifications**: Send certification and training reminders to workers via WhatsApp
- **Document Upload**: Workers can upload certificates and documents by sending them as WhatsApp attachments
- **Two-way Communication**: System can receive and process messages from workers

## Architecture

The integration consists of:
- **WhatsApp Service** (`app/whatsapp_service.py`): Handles sending messages and downloading media
- **Webhook Endpoints** (`app/whatsapp_webhook.py`): Receives incoming messages from WhatsApp
- **Document Storage** (`app/document_storage.py`): Stores uploaded documents
- **Configuration** (`app/config.py`): Manages WhatsApp credentials
- **API Endpoints** (`app/main.py`): Notification and document management endpoints

## Prerequisites

1. A Meta (Facebook) Developer account
2. A business phone number (or use Meta's test number for development)
3. Access to deploy your backend to a public URL (required for webhooks)

## Step 1: Create Meta Developer Account

1. Go to https://developers.facebook.com
2. Click "Get Started" or "Log In"
3. Complete the registration process
4. Verify your email address

## Step 2: Create WhatsApp Business App

1. Go to https://developers.facebook.com/apps
2. Click "Create App"
3. Select "Business" as the app type
4. Fill in your app details:
   - **App Name**: Flow Cert WhatsApp Integration
   - **App Contact Email**: Your email
   - **Business Account**: Select or create a business account
5. Click "Create App"

## Step 3: Add WhatsApp Product

1. In your app dashboard, scroll to "Add Products to Your App"
2. Find "WhatsApp" and click "Set Up"
3. Follow the setup wizard to configure WhatsApp

## Step 4: Get Your Credentials

### 4.1 Phone Number ID

1. Navigate to **WhatsApp > API Setup** in the left sidebar
2. Find "Phone number ID" (looks like: `123456789012345`)
3. Copy this value for `WHATSAPP_PHONE_NUMBER_ID`

### 4.2 Access Token

**For Development (Temporary Token):**
1. In WhatsApp > API Setup
2. Click the "Generate Token" button
3. Copy the temporary token (valid for 24 hours)
4. Use this for `WHATSAPP_ACCESS_TOKEN`

**For Production (Permanent Token):**
1. Go to **Business Settings > System Users** (top right menu)
2. Click "Add" to create a new system user
3. Give it a name like "FlowCert WhatsApp Bot"
4. Select "Admin" role
5. Click "Add Assets" and assign your WhatsApp Business Account
6. Click "Generate New Token"
7. Select your app and check `whatsapp_business_messaging` permission
8. Copy the permanent token for `WHATSAPP_ACCESS_TOKEN`

### 4.3 Business Account ID

1. Go to **Settings > WhatsApp Business Account**
2. Find "WhatsApp Business Account ID"
3. Copy this value for `WHATSAPP_BUSINESS_ACCOUNT_ID`

Alternatively, check the URL when viewing WhatsApp settings - it contains the account ID.

### 4.4 App Secret

1. Go to **Settings > Basic** in the left sidebar
2. Find "App Secret"
3. Click "Show" (you may need to re-enter your password)
4. Copy this value for `WHATSAPP_APP_SECRET`

### 4.5 Verify Token

This is **not** provided by Meta - you create it yourself.

1. Generate a random, secure string (e.g., `my_secure_verify_token_abc123xyz`)
2. Keep it secret - you'll use it when setting up webhooks
3. Use this value for `WHATSAPP_VERIFY_TOKEN`

## Step 5: Configure Environment Variables

### 5.1 Where to Add Your Keys

Create a `.env` file in the `backend/` directory:

```bash
cd backend
cp .env.example .env
```

### 5.2 Edit the .env File

Open `backend/.env` and add your credentials:

```bash
# 👇 ADD YOUR WHATSAPP BUSINESS API CREDENTIALS HERE 👇

WHATSAPP_ACCESS_TOKEN=EAAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
WHATSAPP_PHONE_NUMBER_ID=123456789012345
WHATSAPP_BUSINESS_ACCOUNT_ID=123456789012345
WHATSAPP_VERIFY_TOKEN=my_secure_verify_token_abc123xyz
WHATSAPP_APP_SECRET=abc123def456ghi789jkl012mno345pq

# Optional: API Version (defaults to v21.0)
# WHATSAPP_API_VERSION=v21.0
```

**Important**: 
- Never commit the `.env` file to git
- Keep these credentials secure
- Rotate tokens regularly

## Step 6: Set Up Webhooks

Webhooks allow your application to receive incoming WhatsApp messages.

### 6.1 Deploy Your Backend

Your backend must be publicly accessible for webhooks to work. Deploy to:
- Fly.io (current deployment)
- Heroku
- AWS/GCP/Azure
- Any service with a public URL

Example Fly.io deployment URL: `https://your-app.fly.dev`

### 6.2 Configure Webhook in Meta Dashboard

1. Go to **WhatsApp > Configuration** in your Meta app
2. Find "Webhook" section
3. Click "Edit"
4. Enter your webhook details:
   - **Callback URL**: `https://your-app.fly.dev/whatsapp/webhook`
   - **Verify Token**: The `WHATSAPP_VERIFY_TOKEN` you created in Step 4.5
5. Click "Verify and Save"

If verification succeeds, you'll see a checkmark. If it fails:
- Ensure your backend is running and publicly accessible
- Check that the verify token matches exactly
- Check your backend logs for errors

### 6.3 Subscribe to Webhook Fields

1. In the same Webhook section
2. Click "Manage" under Webhook fields
3. Subscribe to:
   - ✅ **messages** (required for receiving messages)
4. Click "Save"

## Step 7: Add a Phone Number

### For Testing (Recommended First)

Meta provides a test phone number:
1. In **WhatsApp > API Setup**
2. Find "To" phone number field
3. Add your personal WhatsApp number
4. You'll receive a verification code on WhatsApp
5. Enter the code to verify

Now you can receive messages from your personal number during testing.

### For Production

1. Go to **WhatsApp > Getting Started**
2. Click "Add Phone Number"
3. Follow the process to add your business phone number
4. Complete phone number verification
5. Note: This may require business verification

## Step 8: Test the Integration

### 8.1 Check Configuration Status

Make a request to verify your configuration:

```bash
curl https://your-app.fly.dev/whatsapp/config
```

Expected response:
```json
{
  "is_configured": true,
  "missing_credentials": [],
  "api_version": "v21.0"
}
```

If `is_configured` is `false`, check the `missing_credentials` array.

### 8.2 Test Sending a Notification

Send a certification reminder:

```bash
curl -X POST https://your-app.fly.dev/notifications/certification-reminder/1
```

This will send a WhatsApp message to the worker associated with certification ID 1.

### 8.3 Test Receiving Messages

1. Send a text message to your WhatsApp Business number
2. Check your backend logs - you should see:
   - Webhook verification log
   - Message received log
   - Automatic reply sent

3. Send a document/image to your WhatsApp Business number
4. Check the logs and verify:
   - Document downloaded
   - Document stored in system
   - Confirmation message sent back

### 8.4 Test Document Upload

```bash
# View uploaded documents
curl https://your-app.fly.dev/documents

# Get specific document
curl https://your-app.fly.dev/documents/DOC-1
```

## Usage Examples

### Send Certification Reminder

Via API:
```bash
POST /notifications/certification-reminder/{certification_id}
```

Response:
```json
{
  "status": "success",
  "message": "Reminder sent",
  "whatsapp_response": { ... }
}
```

### Send Training Reminder

Via API:
```bash
POST /notifications/training-reminder/{training_id}
```

### Retrieve Uploaded Documents

```bash
# Get all documents
GET /documents

# Get documents for a specific worker
GET /documents?worker_id=1

# Get documents from a specific phone number
GET /documents?from_phone=+971501234567
```

### Associate Document with Worker

```bash
POST /documents/DOC-1/associate-worker/123
```

### Associate Document with Certification

```bash
POST /documents/DOC-1/associate-certification/456
```

## How Workers Upload Documents

1. Worker receives WhatsApp message (certification reminder)
2. Worker opens WhatsApp and finds your business number
3. Worker attaches a document/photo (certificate, ID, etc.)
4. Worker sends the message
5. System automatically:
   - Downloads the document
   - Stores it in the system
   - Sends confirmation to worker
6. Admin can view all uploaded documents in the system
7. Admin can associate documents with workers/certifications

## Troubleshooting

### "WhatsApp not configured" Error

Check that all environment variables are set:
```bash
poetry run python -c "from app.config import whatsapp_config; print(whatsapp_config.get_missing_credentials())"
```

### Webhook Verification Fails

1. Check that your backend is publicly accessible
2. Verify the `WHATSAPP_VERIFY_TOKEN` matches exactly
3. Check backend logs for errors
4. Ensure the webhook URL ends with `/whatsapp/webhook`

### Messages Not Being Received

1. Check webhook subscription includes "messages"
2. Verify webhook callback URL is correct
3. Check backend logs when sending a message
4. Ensure your phone number is verified to send to the test number

### "Invalid Signature" Error

The `WHATSAPP_APP_SECRET` is incorrect. Update it in your `.env` file.

### Access Token Expired

Temporary tokens expire after 24 hours. For production:
- Generate a permanent System User token (see Step 4.2)
- Store it securely in your `.env` file

### Rate Limits

WhatsApp has rate limits:
- Test numbers: Limited messages per day
- Production numbers: Higher limits based on account tier
- Check Meta's documentation for current limits

## Security Best Practices

1. **Never commit credentials**: Add `.env` to `.gitignore`
2. **Use environment variables**: Never hardcode tokens in code
3. **Rotate tokens regularly**: Generate new access tokens periodically
4. **Verify webhook signatures**: The integration already does this
5. **Use HTTPS**: Always use HTTPS for webhook URLs
6. **Restrict access**: Limit who can access your Meta Developer account
7. **Monitor usage**: Check Meta dashboard for unusual activity

## Production Checklist

Before going to production:

- [ ] Generate permanent System User access token
- [ ] Add and verify business phone number
- [ ] Complete business verification (if required)
- [ ] Set up webhook with production URL
- [ ] Test sending and receiving messages
- [ ] Test document upload flow
- [ ] Set up monitoring and alerts
- [ ] Document incident response procedures
- [ ] Train staff on using the system
- [ ] Review Meta's terms of service and policies
- [ ] Set up billing alerts if using paid tier

## Costs

- **Meta/Facebook charges**: Check https://developers.facebook.com/docs/whatsapp/pricing/
- **Business-initiated conversations**: Charged per conversation
- **User-initiated conversations**: Free (first 1000/month, varies by tier)
- **Free tier**: Available for testing and small deployments

## Support and Resources

- **Meta Documentation**: https://developers.facebook.com/docs/whatsapp
- **API Reference**: https://developers.facebook.com/docs/whatsapp/cloud-api/reference/
- **Business Manager**: https://business.facebook.com/
- **Developer Support**: https://developers.facebook.com/support/

## Next Steps

1. Complete the setup steps above
2. Test with the test phone number
3. Train your team on the system
4. Gradually roll out to workers
5. Monitor usage and feedback
6. Iterate based on user needs

For questions or issues, refer to the Meta documentation or contact your system administrator.
