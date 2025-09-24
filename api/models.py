import secrets

from django.db import models

from account.models import Accounts


# Create your models here.
def generate_token():
    return secrets.token_hex(16)


class Token(models.Model):
    user = models.ForeignKey(Accounts, on_delete=models.CASCADE)
    token = models.CharField(max_length=100, default=generate_token)
