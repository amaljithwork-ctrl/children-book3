from .models import SEOData


def seo(request):

    path = request.path.strip('/')

    if path == "":
        page = "home"
    else:
        page = path.split('/')[0]

    seo_data = SEOData.objects.filter(
        page=page
    ).first()

    return {
        "seo": seo_data
    }