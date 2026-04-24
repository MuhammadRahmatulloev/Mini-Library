from django.contrib import messages
from django.shortcuts import redirect


def get_session_user(request):
    from app.models import UserModel
    user_id = request.session.get('user_id')
    if not user_id:
        return None
    return UserModel.objects.filter(id=user_id).first()


class SessionLoginRequiredMixin:
    login_url = 'login'
    login_message = 'You need to login first!'

    def dispatch(self, request, *args, **kwargs):
        if not request.session.get('user_id'):
            messages.error(request, self.login_message)
            return redirect(self.login_url)
        return super().dispatch(request, *args, **kwargs)


class OwnerOrAdminRequiredMixin(SessionLoginRequiredMixin):
    owner_field = 'created_by'
    fail_redirect = 'home'

    def dispatch(self, request, *args, **kwargs):
        if not request.session.get('user_id'):
            messages.error(request, self.login_message)
            return redirect(self.login_url)

        from app.models import UserModel
        pk = kwargs.get('pk')
        if pk:
            queryset = self.get_queryset()
            obj = queryset.filter(pk=pk).first()
            if obj:
                user_id = request.session.get('user_id')
                user = UserModel.objects.filter(id=user_id).first()
                owner = getattr(obj, self.owner_field, None)
                is_admin = user and user.is_admin

                if owner and owner.id != user_id and not is_admin:
                    messages.error(request, "You can only modify your own content!")
                    return redirect(self.fail_redirect)

        return super(SessionLoginRequiredMixin, self).dispatch(request, *args, **kwargs)


class AdminRequiredMixin(SessionLoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.session.get('user_id'):
            messages.error(request, self.login_message)
            return redirect(self.login_url)

        from app.models import UserModel
        user_id = request.session.get('user_id')
        user = UserModel.objects.filter(id=user_id).first()
        if not user or not user.is_admin:
            messages.error(request, "Admin access required!")
            return redirect('home')

        return super(SessionLoginRequiredMixin, self).dispatch(request, *args, **kwargs)