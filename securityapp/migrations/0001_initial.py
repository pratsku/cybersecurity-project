from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
        name="DemoUser",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("username", models.CharField(max_length=50, unique=True)),
            ("password", models.CharField(max_length=32)),
            ("email", models.EmailField(max_length=254)),
            ("full_name", models.CharField(max_length=100)),
            ("is_admin", models.BooleanField(default=False)),
            ("secret", models.CharField(max_length=200))]),
        migrations.CreateModel(
        name="Note",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("title", models.CharField(max_length=100)),
            ("body", models.TextField()),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="securityapp.demouser"))])]
