from django.shortcuts import render
from rest_framework.generics import CreateAPIView, RetrieveUpdateDestroyAPIView,ListAPIView
from rest_framework.views import APIView
from .models import User
from rest_framework.permissions import AllowAny,IsAuthenticated
from .serializers import RegisterSerializer, ProfileSerializer
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.parsers import MultiPartParser, FormParser
# from rest_framework.views import APIView
from rest_framework.response import Response
from django.core.cache import cache
# Create your views here.

class RegisterView(CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        serializer.save()
        cache.clear()

# class ProfileView(APIView):
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         serializer = RegisterSerializer(request.user)
#         return Response(serializer.data)


class ProfileView(RetrieveUpdateDestroyAPIView):
    serializer_class = ProfileSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get_object(self):
        return self.request.user
    
    def perform_update(self, serializer):
        serializer.save()
        cache.clear()

    def perform_destroy(self, instance):
        instance.delete()
        cache.clear()
    
# class DeleteProfileView(DestroyAPIView):
#     serializer_class = RegisterSerializer
#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated] 

#     def get_object(self):
#         return self.request.user


#API VIEW FOR USER CONNECTION 

class UserListView(ListAPIView):
    serializer_class = ProfileSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        cache_key = (
            f"users_{self.request.user.id}_"
            f"{self.request.query_params.urlencode()}"
            )

        cached_ids = cache.get(cache_key)

        if cached_ids is not None:
            return User.objects.filter(id__in=cached_ids)

        queryset = User.objects.filter(
            is_superuser=False
            ).exclude(
                id=self.request.user.id
            )
    
        search = self.request.query_params.get("search")
        role = self.request.query_params.get("role")

        if search:
            queryset = queryset.filter(
                username__icontains=search
            )

        if role and role != "all":
            queryset = queryset.filter(
                role__iexact=role
            )
        
        cache.set(
            cache_key,
            list(queryset.values_list("id", flat=True)),
            timeout=300
        )

        return queryset
    
    def get_serializer_context(self):
        context = super().get_serializer_context()

        context["request"] = self.request

        return context

class AddConnectionView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]


    def post(self, request, pk):

        try:
            target_user = User.objects.get(id=pk)

            request.user.connections.add(target_user)

            return Response({
                "message": "Connection added"
            })
        
        except User.DoesNotExist:
            return Response({
                "error" : "User not found"
            }, status=404)
        
class RemoveConnectionView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]


    def delete(self, request, pk):

        try:
            target_user = User.objects.get(id=pk)

            request.user.connections.remove(target_user)

            return Response(
                {"messaage" : "Connection removed"}
            )     
        except User.DoesNotExist:
            return Response({
                "error" : "User not found"
            }, status=404)
            
    
