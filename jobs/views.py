from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from .models import Job
from .serializers import JobSerializer
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.core.cache import cache
# Create your views here.

class JobListCreateView(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]
    authentication_classes = [JWTAuthentication]

    def get(self,request):

        page = request.GET.get("page",1)

        cache_key = f"jobs_page_{page}"
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)


        jobs = Job.objects.all().order_by("-created_at")

        paginator = PageNumberPagination()
        paginator.page_size = 12

        result_page = paginator.paginate_queryset(
           jobs,
           request 
        )
        serializer = JobSerializer(result_page, many=True)

        response_data = {
            "count": jobs.count(),
            "next": paginator.get_next_link(),
            "previous":paginator.get_previous_link(),
            "results": serializer.data,
            }
       
        
        cache.set(
            cache_key,
            response_data,
            timeout=60 * 5
        )
        return Response(response_data)
    
    def post(self, request):
        serializer = JobSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(user=request.user)

            for page in range(1, 20):
                cache.delete(f"jobs_page_{page}") #if new job get created old cache get clear which is no use
            return Response(
                serializer.data,
                status = status.HTTP_201_CREATED
            )
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
    
class JobDetailsView(APIView):
    def get(self,request,pk):

        cache_key = f"job_{pk}"
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)
        
        job = Job.objects.get(pk=pk)
        serializer = JobSerializer(job)
        cache.set(
            cache_key,
            serializer.data,
            timeout=60 * 10
        )
        return Response(serializer.data)