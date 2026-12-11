import asyncio
from datetime import datetime, timezone
from uuid import uuid4

from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy import text

from app.db.session import engine
from app.models.knowledge import KnowledgeArticle, KnowledgeChunk
from app.services.chunking import chunk_text
from app.services.embeddings import embed_texts


def utcnow():
    return datetime.now(timezone.utc)


ARTICLES = [
    {
        "title": "How to update your payment method",
        "category": "billing",
        "content": (
            "To update your payment method:\n\n"
            "1. Log in to your account.\n"
            "2. Go to Settings → Billing.\n"
            "3. Click “Update payment method”.\n"
            "4. Enter your new card details and save.\n\n"
            "If you see a 403 error when opening the billing portal, your session may have expired "
            "or your account may have restricted permissions. Try logging out and back in. "
            "Enterprise customers can also contact their account manager for assistance."
        ),
    },
    {
        "title": "Why is my account restricted?",
        "category": "billing",
        "content": (
            "Accounts are typically restricted when a payment fails or when an invoice remains unpaid "
            "for more than 14 days.\n\n"
            "To restore access:\n"
            "1. Update your payment method under Settings → Billing.\n"
            "2. Pay any outstanding invoices.\n"
            "3. Wait a few minutes for the system to re-enable access.\n\n"
            "If the problem persists after updating your payment details, contact support with your "
            "account email and we will manually review the restriction."
        ),
    },
    {
        "title": "Understanding unexpected charges on your invoice",
        "category": "billing",
        "content": (
            "Unexpected charges are most often caused by:\n"
            "- Additional seats added during the billing period\n"
            "- Usage overages (API calls, storage, or premium features)\n"
            "- Prorated charges when changing plans mid-cycle\n\n"
            "You can review a detailed breakdown of every line item in Settings → Billing → Invoices. "
            "Click the invoice number to see seat changes and usage records.\n\n"
            "If you believe a charge is incorrect, open a support ticket and include the invoice number. "
            "We can issue adjustments for billing errors."
        ),
    },
    {
        "title": "Password reset emails not arriving",
        "category": "account",
        "content": (
            "If you do not receive a password reset email:\n\n"
            "1. Check your spam / junk folder.\n"
            "2. Confirm you are using the same email address registered on the account.\n"
            "3. Wait at least 10–15 minutes — delivery can occasionally be delayed.\n"
            "4. Try requesting the reset from an incognito/private window.\n\n"
            "Corporate email systems sometimes block automated messages. Ask your IT team to allowlist "
            "our sending domain. If the email still does not arrive after 30 minutes, contact support "
            "so we can manually trigger a reset link."
        ),
    },
    {
        "title": "How to add additional admin users",
        "category": "how_to",
        "content": (
            "You can add additional admin users on Pro and Enterprise plans.\n\n"
            "Steps:\n"
            "1. Go to Settings → Team.\n"
            "2. Click “Invite member”.\n"
            "3. Enter the email address and select the Admin role.\n"
            "4. Send the invitation.\n\n"
            "Free plans are limited to a single admin. To add more admins, upgrade to a Pro plan. "
            "Enterprise customers can request custom role configurations through their account manager."
        ),
    },
    {
        "title": "Setting up SAML Single Sign-On (SSO)",
        "category": "account",
        "content": (
            "SAML SSO is available on Enterprise plans.\n\n"
            "To configure SSO:\n"
            "1. Go to Settings → Security → Single Sign-On.\n"
            "2. Enter your Identity Provider (IdP) metadata URL or upload the metadata XML.\n"
            "3. Copy the Assertion Consumer Service (ACS) URL and Entity ID we provide and paste them "
            "into your IdP configuration.\n"
            "4. Map the required attributes (email, firstName, lastName).\n"
            "5. Test the connection before enabling it for all users.\n\n"
            "Common errors:\n"
            "- Incorrect ACS URL is the most frequent cause of login failures.\n"
            "- Make sure the NameID format is set to email address.\n\n"
            "Enabling SSO does not change your per-seat pricing."
        ),
    },
    {
        "title": "API rate limits and 429 errors",
        "category": "technical",
        "content": (
            "Our standard rate limits are:\n"
            "- Free plan: 60 requests per minute\n"
            "- Pro plan: 600 requests per minute\n"
            "- Enterprise: custom limits (contact support)\n\n"
            "When you exceed the limit you will receive HTTP 429 responses. The response includes a "
            "Retry-After header indicating how many seconds to wait.\n\n"
            "Best practices:\n"
            "- Implement exponential backoff.\n"
            "- Cache responses when possible.\n"
            "- Spread requests evenly instead of sending large bursts.\n\n"
            "If you are well under the documented limits and still receive 429s, there may be a "
            "temporary platform issue or an incorrect limit applied to your key. Open a ticket with "
            "the approximate timestamps and we will investigate."
        ),
    },
    {
        "title": "Dashboard charts showing incorrect numbers",
        "category": "bug",
        "content": (
            "If dashboard charts do not match the detailed data views, try the following:\n\n"
            "1. Hard-refresh the page (Ctrl/Cmd + Shift + R).\n"
            "2. Clear your browser cache.\n"
            "3. Check whether any filters (date range, team, project) are applied on one view but not the other.\n\n"
            "Known issue: There is an intermittent caching problem that can cause the “Active Users” "
            "chart to show inflated numbers for up to 2 hours after large data imports. "
            "A fix is scheduled for the next release.\n\n"
            "If the discrepancy persists after 24 hours, please report it with screenshots of both "
            "the chart and the detailed list."
        ),
    },
    {
        "title": "Exporting audit logs",
        "category": "how_to",
        "content": (
            "Audit log export is available on Enterprise plans.\n\n"
            "To export logs:\n"
            "1. Go to Settings → Security → Audit Logs.\n"
            "2. Select the date range (maximum 90 days per export).\n"
            "3. Click “Export as CSV”.\n\n"
            "The export contains timestamp, actor, action, IP address, and target resource. "
            "For longer retention or automated exports, contact your account manager about the "
            "Compliance Add-on, which supports scheduled exports and longer retention periods."
        ),
    },
    {
        "title": "Handling suspicious login notifications",
        "category": "security",
        "content": (
            "We send “new login from unknown device” emails whenever a login occurs from a new IP "
            "address or device fingerprint.\n\n"
            "Recommended actions:\n"
            "1. Ask the affected users whether they recognize the login.\n"
            "2. If the login is unrecognized, force a password reset for those accounts immediately.\n"
            "3. Review active sessions under Settings → Security → Active Sessions and revoke any "
            "that look suspicious.\n"
            "4. Consider enabling mandatory 2FA / MFA for all users.\n\n"
            "If you see multiple alerts from the same geographic region in a short time window, "
            "contact support so we can temporarily increase monitoring on your account."
        ),
    },
    {
        "title": "What happens when a payment fails?",
        "category": "billing",
        "content": (
            "When a payment fails we automatically retry several times over a 7-day period. "
            "During this time you will receive email notifications.\n\n"
            "If all retries fail:\n"
            "- The account is marked past_due.\n"
            "- Access to paid features may be restricted.\n"
            "- You will see a banner in the product prompting you to update your payment method.\n\n"
            "Updating the payment method and successfully charging the outstanding amount usually "
            "restores full access within a few minutes."
        ),
    },
    {
        "title": "Difference between Free, Pro and Enterprise plans",
        "category": "how_to",
        "content": (
            "Free plan:\n"
            "- 1 admin user\n"
            "- Basic features\n"
            "- Community support\n\n"
            "Pro plan:\n"
            "- Multiple admin users\n"
            "- Higher API rate limits\n"
            "- Email support\n"
            "- Advanced analytics\n\n"
            "Enterprise plan:\n"
            "- SAML SSO\n"
            "- Audit log export\n"
            "- Custom rate limits\n"
            "- Dedicated account manager\n"
            "- Priority support + uptime SLA\n\n"
            "You can upgrade at any time from Settings → Billing. Downgrades take effect at the "
            "end of the current billing cycle."
        ),
    },
    {
        "title": "How rate limits are applied to API keys",
        "category": "technical",
        "content": (
            "Rate limits are applied per API key, not per account. If you have multiple keys, "
            "each key has its own independent quota.\n\n"
            "Limits reset every minute on a rolling window. Burst traffic that exceeds the "
            "per-minute quota will receive 429 responses even if the daily volume is low.\n\n"
            "Enterprise customers can request higher limits or dedicated keys with custom quotas."
        ),
    },
    {
        "title": "Forcing a password reset for security reasons",
        "category": "security",
        "content": (
            "Administrators on Pro and Enterprise plans can force a password reset for any user:\n\n"
            "1. Go to Settings → Team.\n"
            "2. Find the user and open the action menu.\n"
            "3. Select “Force password reset”.\n\n"
            "The user will be logged out of all sessions and must set a new password on next login. "
            "This is the recommended response when you receive multiple suspicious login alerts."
        ),
    },
]


async def seed_knowledge():
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(SQLModel.metadata.create_all)

    async with AsyncSession(engine) as session:
        # Optional: clear existing knowledge data
        await session.exec(text("DELETE FROM knowledge_chunk"))
        await session.exec(text("DELETE FROM knowledge_article"))
        await session.commit()

        print(f"Seeding {len(ARTICLES)} articles...")

        for article_data in ARTICLES:
            article = KnowledgeArticle(
                id=uuid4(),
                title=article_data["title"],
                category=article_data["category"],
                content=article_data["content"],
                source="help_center",
            )
            session.add(article)
            await session.flush()

            chunks = chunk_text(article_data["content"])
            print(f"  → {article.title}: {len(chunks)} chunks")

            # Embed all chunks for this article in one batch
            embeddings = embed_texts(chunks)

            for idx, (chunk_content, embedding) in enumerate(zip(chunks, embeddings)):
                chunk = KnowledgeChunk(
                    id=uuid4(),
                    article_id=article.id,
                    content=chunk_content,
                    chunk_index=idx,
                    embedding=embedding,
                )
                session.add(chunk)

        await session.commit()
        print("Knowledge base seeded successfully.")


if __name__ == "__main__":
    asyncio.run(seed_knowledge())