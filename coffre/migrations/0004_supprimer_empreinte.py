from django.db import migrations


class Migration(migrations.Migration):
    """13 déc : Rose ne calcule plus d'empreinte (hash). Take It Down et StopNCII le font eux-mêmes."""

    dependencies = [("coffre", "0003_etat_dossier")]

    operations = [migrations.DeleteModel(name="Empreinte")]
