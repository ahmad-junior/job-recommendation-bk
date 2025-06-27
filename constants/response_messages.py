PASSWORD_ERROR_MESSAGE: str = (
    "Password must be at least 8 characters long and contain letters and numbers."
)
USER_REGISTERED_MESSAGE: str = "User registered successfully."
USER_EXISTS_MESSAGE: str = "A user with this email already exists."
USER_NOT_FOUND_MESSAGE: str = "User not found with the provided email."
INVALID_CREDENTIALS_MESSAGE: str = "Invalid email or password."
UNVERIFIED_USER_MESSAGE: str = "Please verify your account before logging in."
ACCOUNT_LOCKED_MESSAGE: str = (
    "Your account is locked due to too many failed login attempts. Please try again later."
)
FORBIDDEN_MESSAGE: str = "You do not have permission to perform this action."
OTP_SENT_MESSAGE: dict = {"message": "OTP has been sent to your email."}
EMAIL_VERIFY_SUCCESS_MESSAGE: dict = {"message": "Email verified successfully."}
USER_LOGOUT_MESSAGE: dict = {"message": "User logged out successfully."}
SAME_PASSWORD_MESSAGE: str = "You cannot set the same password as before."
FORGOT_PASSWORD_SUCCESS_MESSAGE: dict = {"message": "Password has been reset successfully."}
PASSWORD_CHANGE_SUCCESS_MESSAGE: dict = {"message": "Password changed successfully."}
INVALID_OTP_MESSAGE: str = "Invalid or expired OTP."
ALREADY_VERIFIED_USER_MESSAGE: str = "User is already verified. Please try to login."
INACTIVE_USER_MESSAGE: str = (
    "Your account isn't active. Please reach out to support for assistance."
)


OTP_TEMPLATE: str = "email/otp.html"
OTP_SUBJECT: str = "JRS | OTP | One Time Password"


def otp_already_exists_message(remaining_time: str) -> str:
    temp: str = "OTP already exists. Please wait, try again in {time}"
    return temp.format(time=remaining_time)


def too_many_otp_requests_message(remaining_time: str) -> str:
    temp: str = "Too many OTP requests. Try again in {time}."
    return temp.format(time=remaining_time)
