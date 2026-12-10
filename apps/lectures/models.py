from django.db import models
from django.conf import settings
from apps.academics.models import ClassRoom, Section, Subject


class DailyLecture(models.Model):
    date = models.DateField(db_index=True)
    class_room = models.ForeignKey(ClassRoom, on_delete=models.CASCADE, related_name='lecture_logs')
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='lecture_logs')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='lecture_logs')
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conducted_lectures'
    )
    chapter_name = models.CharField(max_length=200, help_text="Chapter / Unit Title")
    topic = models.CharField(max_length=255, help_text="Specific topic covered today")
    learning_objectives = models.TextField(blank=True, help_text="Key concepts taught")
    classwork_description = models.TextField(help_text="Exercises, formulas, or questions solved in class")
    homework_assigned = models.TextField(blank=True, help_text="Homework task given to students")
    present_students_count = models.PositiveIntegerField(default=0)
    absent_students_count = models.PositiveIntegerField(default=0)
    copies_checked_count = models.PositiveIntegerField(default=0, help_text="Number of student notebooks checked")
    audio_recording = models.FileField(upload_to='lecture_recordings/', blank=True, null=True, help_text="Recorded voice note or audio lecture (MP3, WebM, WAV)")
    video_url = models.URLField(blank=True, help_text="Optional YouTube / Drive lecture link")
    attachment = models.FileField(upload_to='lecture_notes/', blank=True, null=True, help_text="PDF notes, handouts, or whiteboard photo")
    remarks = models.TextField(blank=True, help_text="Student discipline, pacing, or coordinator feedback")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']
        verbose_name = 'Daily Lecture Record'
        verbose_name_plural = 'Daily Lecture Records'

    def __str__(self):
        return f"{self.date} - {self.class_room.name} ({self.subject.name}): {self.topic}"


from apps.students.models import Student


class Homework(models.Model):
    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active / In-Progress'
        SUBMITTED = 'SUBMITTED', 'Submitted & Checked'
        ARCHIVED = 'ARCHIVED', 'Archived'

    class_room = models.ForeignKey(ClassRoom, on_delete=models.CASCADE, related_name='homework_assignments')
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='homework_assignments')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='homework_assignments')
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='assigned_homeworks'
    )
    title = models.CharField(max_length=200, help_text="e.g. Science Chapter 2 Review Questions / Daily Diary")
    description = models.TextField(help_text="Detailed instructions or reference pages", blank=True, default='')
    assigned_date = models.DateField()
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    diary_image = models.ImageField(
        upload_to='homework_diary_images/',
        blank=True,
        null=True,
        help_text="Photo / Picture of written diary, whiteboard, notebook, or textbook page"
    )
    attachment = models.FileField(upload_to='homework_attachments/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-assigned_date', '-created_at']
        verbose_name = 'Homework / Class Diary'
        verbose_name_plural = 'Homework & Diary Records'

    def __str__(self):
        return f"{self.title} - {self.class_room.name} ({self.subject.name})"

    @property
    def diary_photo_url(self):
        if self.diary_image:
            try:
                return self.diary_image.url
            except Exception:
                return None
        if self.attachment:
            try:
                name = self.attachment.name.lower()
                if any(name.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.webp', '.gif']):
                    return self.attachment.url
            except Exception:
                return None
        return None


class HomeworkSubmission(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = 'SUBMITTED', 'Submitted (Pending Review)'
        EVALUATED = 'EVALUATED', 'Evaluated & Graded'
        RESUBMISSION_REQUIRED = 'RESUBMISSION_REQUIRED', 'Needs Revision / Incomplete'

    homework = models.ForeignKey(Homework, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='homework_submissions')
    submission_text = models.TextField(blank=True, help_text="Typed answer or student note")
    submission_file = models.FileField(upload_to='homework_submissions/', blank=True, null=True, help_text="Photo of notebook page or PDF")
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.SUBMITTED)
    obtained_marks = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    max_marks = models.DecimalField(max_digits=5, decimal_places=2, default=10.00)
    teacher_feedback = models.TextField(blank=True, help_text="Teacher's remarks & grading notes")
    evaluated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='evaluated_homeworks'
    )
    evaluated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-submitted_at']
        unique_together = ('homework', 'student')
        verbose_name = 'Homework Submission'
        verbose_name_plural = 'Homework Submissions'

    def __str__(self):
        return f"Submission by {self.student.get_full_name()} for {self.homework.title} - {self.get_status_display()}"

