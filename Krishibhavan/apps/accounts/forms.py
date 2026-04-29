
from django import forms
from captcha.fields import CaptchaField

class CaptchaLoginForm(forms.Form):
    # This form only handles the captcha validation
    captcha = CaptchaField()