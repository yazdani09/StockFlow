import time, logging
from django.http import HttpResponse
from django.conf import settings
from django.core.exceptions import PermissionDenied


class RequestLoggerMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.time()

        response = self.get_response(request)

        execution_time = time.time() - start_time

        print(f"{request.path} took {execution_time:.4f} seconds")

        return response


class MaintenanceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (
            settings.MAINTENANCE_MODE
            and not request.path.startswith("/admin")
            and not request.path.startswith("/login")
            and not request.path.startswith("/maintenance")
        ):
            return HttpResponse("StockFlow is under maintenance.")
        
        return self.get_response(request)

class ErrorHandlingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request ):

        response = self.get_response(request)
        return response

    def process_exception(self, request, exception):
        logger.exception("An error occurred")

        if isinstance(exception, PermissionDenied):
            return HttpResponse("Permission Denied", status=403)
        
        if isinstance(exception, ZeroDivisionError):
            return HttpResponse("Calculation error occurred!", status=500)
        else:
            return HttpResponse("something went wrong", status=500)
  
logger = logging.getLogger(__name__)


class ViewInfoMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        if view_func.__name__ == "product_detail":
            product_id = view_kwargs.get("id")
            if product_id == 15:
                return HttpResponse("This product is restricted!", status=403)

        print(view_func.__name__,)  


class TemmplateResponseMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response
         

    def __call__(self, request):

        response = self.get_response(request)
        return response

    def process_template_response(self, request, response):

        if response.context_data is not None:
            response.context_data["company"] = "StockFlow Inventory System"
            response.context_data["developer"] = "Abu Yazdani"

        return response 
    