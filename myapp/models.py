from django.contrib.auth.models import User
from django.db import models

# Create your models here.



class Staff(models.Model):

    auth_user = models.ForeignKey(User,on_delete=models.CASCADE )

    def __str__(self):
        return self.auth_user.username


class Ticket(models.Model):
    STATUS_CHOICES = (
        ("unassigned", "Unassigned"),
        ("assigned", "Assigned"),
        ("closed", "Closed"),
    )
    ticket_number = models.CharField(max_length=20, unique=True,  blank=True )
    mail_id = models.CharField( max_length=100, unique=True)
    subject = models.CharField( max_length=500)
    sender = models.CharField( max_length=255)
    date = models.CharField(  max_length=255,  blank=True)
    body = models.TextField()
    cc = models.TextField(    blank=True)
    bcc = models.TextField( blank=True)
    summary = models.TextField( blank=True)
    category = models.CharField( max_length=100,  blank=True )
    sentiment = models.CharField(   max_length=50,   blank=True)
    suggested_reply = models.TextField( blank=True)
    assigned_to = models.ForeignKey( Staff,  on_delete=models.SET_NULL,  null=True,  blank=True)
    status = models.CharField(    max_length=20,    choices=STATUS_CHOICES,    default="unassigned")
    created_at = models.DateTimeField( auto_now_add=True)
    def save(self, *args, **kwargs):

        if not self.ticket_number:

            last_ticket = Ticket.objects.order_by(
                "-id"
            ).first()

            if last_ticket:

                num = int(
                    last_ticket.ticket_number.split("-")[1]
                ) + 1

            else:
                num = 1

            self.ticket_number = (
                f"TKT-{num:03d}"
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return self.ticket_number


class TicketAttachment(models.Model):
    ticket = models.ForeignKey( Ticket,  related_name="attachments",  on_delete=models.CASCADE  )
    filename = models.CharField(    max_length=255 )
    content_type = models.CharField(   max_length=255)
    file = models.FileField(    upload_to="attachments/")
    def __str__(self):
        return self.filename