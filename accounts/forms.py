from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from .models import Profile, Submission


class RegisterForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    role = forms.ChoiceField(
        choices=[('student', 'Student')],
        initial='student'
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])

        if commit:
            user.save()
            Profile.objects.create(
                user=user,
                role=self.cleaned_data['role']
            )

        return user


class SubmissionForm(forms.ModelForm):

    class Meta:
        model = Submission
        fields = [
            'title',
            'description',
            'domain',
            'tech_stack',
            'project_link',
            'project_file'
        ]

        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_project_file(self):
        file = self.cleaned_data.get('project_file')

        if file:
            allowed_extensions = ['.pdf', '.docx', '.zip']
            extension = '.' + file.name.rsplit('.', 1)[-1].lower()

            if extension not in allowed_extensions:
                raise ValidationError(
                    'Only PDF, DOCX and ZIP files are allowed.'
                )

            if file.size > 10 * 1024 * 1024:
                raise ValidationError(
                    'File size must not exceed 10 MB.'
                )

        return file