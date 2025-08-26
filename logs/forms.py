from django import forms
from .models import LogFile

class LogUploadForm(forms.ModelForm):
    class Meta:
        model = LogFile
        fields = ['name', 'file']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter a name for this log file'
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.txt,.log,.csv'
            })
        }
    
    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # Check file size (max 10MB)
            if file.size > 10 * 1024 * 1024:
                raise forms.ValidationError('File size cannot exceed 10MB.')
            
            # Check file extension
            allowed_extensions = ['.txt', '.log', '.csv']
            file_extension = None
            for ext in allowed_extensions:
                if file.name.lower().endswith(ext):
                    file_extension = ext
                    break
            
            if not file_extension:
                raise forms.ValidationError('Only .txt, .log, and .csv files are allowed.')
        
        return file
    
    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name:
            # Remove any potentially harmful characters
            name = ''.join(c for c in name if c.isalnum() or c in (' ', '-', '_', '.'))
            if len(name.strip()) == 0:
                raise forms.ValidationError('Please provide a valid name.')
        return name.strip()
