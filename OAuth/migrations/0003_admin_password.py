from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('OAuth', '0002_adminaccount')]
    operations = [
        migrations.AddField('adminaccount', 'password_hash', models.CharField(blank=True, default='', max_length=256), preserve_default=False),
        migrations.AddField('adminaccount', 'login_challenge_hash', models.CharField(blank=True, default='', max_length=64), preserve_default=False),
    ]
