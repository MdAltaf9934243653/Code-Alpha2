from rest_framework import viewsets, permissions
from .models import Post, Comment, Follow
from .serializers import PostSerializer, CommentSerializer
from rest_framework.decorators import action
from rest_framework.response import Response

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by('-created')
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def comment(self, request, pk=None):
        post = self.get_object()
        serializer = CommentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user, post=post)
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

class FollowViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request):
        target_id = request.data.get('target_id')
        if not target_id:
            return Response({'detail':'target_id required'}, status=400)
        from django.contrib.auth.models import User
        try:
            target = User.objects.get(pk=target_id)
        except User.DoesNotExist:
            return Response({'detail':'user not found'}, status=404)
        if request.user == target:
            return Response({'detail':'cannot follow yourself'}, status=400)
        Follow.objects.get_or_create(follower=request.user, following=target)
        return Response({'status':'followed'})