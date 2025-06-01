from django.db import models


class BaseModel(models.Model):
    """
    An abstract base class for models that require automatic tracking of creation and update times.

    Fields:
        - created_at (DateTimeField): The timestamp when the object was created.
        - updated_at (DateTimeField): The timestamp when the object was last updated.

    Meta:
        abstract = True
    """

    created_at = models.DateTimeField(auto_now_add=True, editable=False)  # type: ignore
    updated_at = models.DateTimeField(auto_now=True, editable=False)  # type: ignore

    class Meta:
        abstract = True
