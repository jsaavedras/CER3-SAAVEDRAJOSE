from rest_framework.routers import SimpleRouter
from .views import ExperienciaViewSet

router = SimpleRouter()
router.register('experiencias', ExperienciaViewSet, basename='experiencia')

urlpatterns = router.urls