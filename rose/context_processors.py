from django.conf import settings


def rose(request):
    return {"SITE_NEUTRE": settings.ROSE_SITE_NEUTRE, "DEMO_ACTIVE": settings.DEBUG}
