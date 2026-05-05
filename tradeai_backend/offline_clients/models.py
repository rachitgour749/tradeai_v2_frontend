from django.db import models
from django.template import Template, Context

class OfflineClient(models.Model):
    clientCode = models.CharField(max_length=100)
    clientName = models.CharField(max_length=100)
    brokerName = models.CharField(max_length=100)
    email = models.EmailField(max_length=254, null=True, blank=True) 
    user = models.CharField(max_length=10)

    def save(self, *args, **kwargs):
        self.brokerName = self.brokerName.upper()
        existing_record = OfflineClient.objects.filter(clientCode=self.clientCode, user=self.user).first()
        if existing_record and existing_record.pk != self.pk:
            raise ValueError("Another record with the same clientCode and user already exists.")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user} - {self.clientName} ({self.brokerName})"
    

class OfflineHolding(models.Model):
    client_id = models.CharField(max_length=50)
    client_name = models.CharField(max_length=200)
    broker_name = models.CharField(max_length=100)
    symbol = models.CharField(max_length=100)
    buy_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField()
    scripcode = models.IntegerField(null=True, blank=True)
    exchange = models.CharField(max_length=10, default='BSE')

    def __str__(self):
        return f"{self.client_name} - {self.symbol}"
    

class SMTPCredentials(models.Model):
    smtp_host = models.CharField(max_length=255)
    smtp_port = models.PositiveIntegerField()
    smtp_username = models.CharField(max_length=255)
    smtp_password = models.CharField(max_length=255)
    use_tls = models.BooleanField(default=True)
    use_ssl = models.BooleanField(default=False)

    def __str__(self) -> str:
        return f'{self.smtp_host} - {self.smtp_username}'
    
    def save(self, *args, **kwargs):
        if not self.pk and SMTPCredentials.objects.exists():
            raise ValueError('There can be only one SMTPCredentials instance')
        return super().save(*args, **kwargs)

    @classmethod
    def get_instance(cls):
        if cls.objects.exists():
            return cls.objects.first()
        return None
    
class EmailTemplate(models.Model):
    subject = models.CharField(max_length=255, help_text="Subject for the email template")
    content = models.TextField(help_text="HTML content for the email template")

    def save(self, *args, **kwargs):
        if not self.pk and EmailTemplate.objects.exists():
            raise ValueError('Only one instance of EmailTemplate is allowed.')
        return super(EmailTemplate, self).save(*args, **kwargs)

    def __str__(self):
        return "Email Template"
    
    def render_content(self, context):
        template = Template(self.content)
        return template.render(Context(context))