from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('alerts', '0008_table_current_waiter'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.CreateModel(
                    name='WaiterCall',
                    fields=[
                        ('id', models.AutoField(primary_key=True, serialize=False)),
                        ('table_number', models.IntegerField()),
                        ('created_at', models.DateTimeField(auto_now_add=True)),
                        ('is_resolved', models.BooleanField(default=False)),
                    ],
                ),
            ],
        ),
    ]