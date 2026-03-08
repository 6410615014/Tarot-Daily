from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='userprofile',
            name='usage_mode',
            field=models.CharField(
                choices=[('general', 'General User'), ('training', 'Training User')],
                default='general',
                max_length=20,
            ),
        ),
    ]
