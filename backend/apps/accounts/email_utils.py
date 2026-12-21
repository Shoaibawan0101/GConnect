
from django.conf import settings
from django.core.mail import EmailMessage, mailers
from django.core.signing import TimestampSigner, BadSignature, SignatureExpired
from django.urls import reverse


signer = TimestampSigner(salt="gconnect.email.verification")


def generate_verification_token(user):
    return signer.sign(str(user.pk))


def verify_email_token(token, max_age=86400):
    try:
        user_id = signer.unsign(token, max_age=max_age)
        return user_id
    except (BadSignature, SignatureExpired):
        return None


def send_verification_email(user, request):
    token = generate_verification_token(user)

    verification_path = reverse(
        'verify_email',
        kwargs={'token': token}
    )

    verification_link = request.build_absolute_uri(
        verification_path
    )

    email = EmailMessage(
        subject="Verify your GConnect account",
        body=(
            f"Hello {user.full_name},\n\n"
            "Thank you for registering with GConnect.\n\n"
            "Please click the link below to verify your email address:\n\n"
            f"{verification_link}\n\n"
            "This verification link will expire in 24 hours.\n\n"
            "If you did not create this account, please ignore this email.\n\n"
            "Regards,\n"
            "GConnect Team"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
        connection=mailers["default"],
    )

    return email.send(fail_silently=False)
