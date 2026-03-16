from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class ChatMessage(models.Model):
    ROLE_CHOICES = (
        ("user", "User"),
        ("bot", "Bot"),
        ("officer", "Officer"), 
    )

    def validate_file_size(value):
        filesize = value.size
        if filesize > 500 * 1024: # 500 KB
            raise ValidationError("ഫയൽ സൈസ് 500 KB-യിൽ താഴെയായിരിക്കണം.")

    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True,db_index=True)
    is_to_officer = models.BooleanField(default=False) 
    is_replied = models.BooleanField(default=False)   
    file = models.FileField(upload_to='chat_attachments/', null=True, blank=True,validators=[validate_file_size])

    # helper to check if file is an image
    def is_image(self):
        if self.file:
            extension = self.file.name.split('.')[-1].lower()
            return extension in ['jpg', 'jpeg', 'png', 'gif', 'webp']
        return False

    def __str__(self):
        return f"{self.user.username} - {self.role}"