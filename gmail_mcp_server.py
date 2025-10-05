# Gmail MCP Server
from mcp.server.fastmcp import FastMCP
from mcp.types import TextContent
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
import sys

# Load environment variables
load_dotenv()

# Instantiate an MCP server client
mcp = FastMCP("Gmail")

@mcp.tool()
def send_email(to_email: str, subject: str, body: str, attachment_path: str = None) -> dict:
    """Send an email via Gmail SMTP"""
    print("CALLED: send_email(to_email: str, subject: str, body: str, attachment_path: str = None) -> dict:")
    
    try:
        # Get email credentials from environment variables
        from_email = os.getenv("GMAIL_EMAIL")
        app_password = os.getenv("GMAIL_APP_PASSWORD")
        
        if not from_email or not app_password:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="Error: Gmail credentials not found. Please set GMAIL_EMAIL and GMAIL_APP_PASSWORD environment variables."
                    )
                ]
            }
        
        # Create the email
        msg = MIMEMultipart()
        msg['From'] = from_email
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Attach the body
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach file if provided
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename= {os.path.basename(attachment_path)}",
            )
            msg.attach(part)
        
        # Connect to Gmail's SMTP server
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(from_email, app_password)
        
        # Send the email
        text = msg.as_string()
        server.sendmail(from_email, to_email, text)
        server.quit()
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Email sent successfully to {to_email} with subject '{subject}'"
                )
            ]
        }
        
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error sending email: {str(e)}"
                )
            ]
        }

@mcp.tool()
def send_math_result_email(to_email: str, math_result: str, input_text: str) -> dict:
    """Send a formatted email with math calculation results"""
    print("CALLED: send_math_result_email(to_email: str, math_result: str, input_text: str) -> dict:")
    
    subject = f"Math Calculation Result for '{input_text}'"
    body = f"""
Math Calculation Results
========================

Input Text: {input_text}
Final Result: {math_result}

This calculation involved:
1. Converting each character to ASCII values
2. Computing the sum of exponentials of those values

Calculation completed successfully.
"""
    
    return send_email(to_email, subject, body)

if __name__ == "__main__":
    print("Starting Gmail MCP Server")
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        mcp.run()  # Run without transport for dev server
    else:
        mcp.run(transport="stdio")  # Run with stdio for direct execution
