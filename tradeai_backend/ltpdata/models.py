from django.db.models import Model, FloatField, DateTimeField, IntegerField
class LTP(Model):
    timestamp = DateTimeField(null=False)
    ltp = FloatField()
    id = IntegerField(primary_key=True)

    class Meta:
        db_table = 'ltp'


