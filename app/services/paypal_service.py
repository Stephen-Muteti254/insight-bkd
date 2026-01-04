from paypalcheckoutsdk.core import PayPalHttpClient, SandboxEnvironment
from paypalcheckoutsdk.payouts import PayoutsPostRequest

environment = SandboxEnvironment(
    client_id=os.getenv("PAYPAL_CLIENT_ID"),
    client_secret=os.getenv("PAYPAL_CLIENT_SECRET")
)
client = PayPalHttpClient(environment)


def send_payout(email, amount):
    request = PayoutsPostRequest()
    request.request_body({
        "sender_batch_header": {
            "email_subject": "InsightPay Withdrawal"
        },
        "items": [{
            "recipient_type": "EMAIL",
            "amount": {
                "value": str(amount),
                "currency": "USD"
            },
            "receiver": email,
            "note": "Survey earnings payout"
        }]
    })

    response = client.execute(request)
    return response
