from django import forms
from .models import DailyLecture, Homework


class DailyLectureForm(forms.ModelForm):
    class Meta:
        model = DailyLecture
        fields = [
            'date', 'class_room', 'section', 'subject', 'chapter_name', 'topic',
            'learning_objectives', 'classwork_description', 'homework_assigned',
            'audio_recording', 'video_url', 'attachment',
            'present_students_count', 'absent_students_count', 'copies_checked_count', 'remarks'
        ]
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'class_room': forms.Select(attrs={'class': 'form-control', 'id': 'id_lecture_class'}),
            'section': forms.Select(attrs={'class': 'form-control', 'id': 'id_lecture_section'}),
            'subject': forms.Select(attrs={'class': 'form-control'}),
            'chapter_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Chapter 3: Linear Equations'}),
            'topic': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Graphical solution of simultaneous equations'}),
            'learning_objectives': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Key concepts taught...'}),
            'classwork_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Problems solved on whiteboard...'}),
            'homework_assigned': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Assigned textbook exercises...'}),
            'audio_recording': forms.FileInput(attrs={'class': 'form-control', 'accept': 'audio/*', 'id': 'id_audio_recording_input'}),
            'video_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.youtube.com/watch?v=...'}),
            'attachment': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx,.png,.jpg,.jpeg'}),
            'present_students_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'absent_students_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'copies_checked_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'remarks': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Class discipline, pace remarks...'}),
        }


class HomeworkForm(forms.ModelForm):
    class Meta:
        model = Homework
        fields = [
            'class_room', 'section', 'subject', 'title', 'description',
            'assigned_date', 'due_date', 'status', 'diary_image', 'attachment'
        ]
        widgets = {
            'class_room': forms.Select(attrs={'class': 'form-control'}),
            'section': forms.Select(attrs={'class': 'form-control'}),
            'subject': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Daily Class Diary / Science Chapter 2 Questions'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional: instructions, book page numbers, or notes...'}),
            'assigned_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'diary_image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'id': 'id_diary_image',
                'onchange': 'previewDiaryImage(this)'
            }),
            'attachment': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx,.zip'}),
        }
