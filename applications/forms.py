from pathlib import Path

from django import forms

from .models import JobApplication


class ApplicationForm(forms.ModelForm):
    max_resume_size = 5 * 1024 * 1024
    allowed_extensions = {'.pdf', '.doc', '.docx'}

    class Meta:
        model = JobApplication
        fields = ['resume']
        widgets = {
            'resume': forms.ClearableFileInput(attrs={'accept': '.pdf,.doc,.docx'}),
        }

    def clean_resume(self):
        resume = self.cleaned_data['resume']
        extension = Path(resume.name).suffix.lower()
        if extension not in self.allowed_extensions:
            raise forms.ValidationError('Upload a PDF, DOC, or DOCX resume.')
        if resume.size > self.max_resume_size:
            raise forms.ValidationError('Resume files must be 5 MB or smaller.')
        return resume

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['resume'].widget.attrs['class'] = 'form-control'


class ApplicationStatusForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select form-select-sm'}),
        }
