from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.urls import reverse


class Crop(models.Model):
    name = models.CharField(max_length=255)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Field(models.Model):
    name = models.CharField(max_length=255)
    area = models.DecimalField(max_digits=7, decimal_places=2)

    class Meta:
        ordering = ["area"]

    def __str__(self):
        return f"{self.name} x {self.area} ha"


class Storage(models.Model):
    name = models.CharField(max_length=255)
    capacity = models.IntegerField(
        validators=[
            MinValueValidator(
                1, "Minimum capacity must be more than 0"
            ),
        ]
    )

    class Meta:
        ordering = ["-capacity"]

    def __str__(self):
        return f"{self.name} x {self.capacity} tons"


class Driver(models.Model):
    first_name = models.CharField(max_length=70)
    last_name = models.CharField(max_length=70)
    phone_number = models.CharField(max_length=20)
    hire_date = models.DateField()
    professional_experience = models.IntegerField(
        validators=[
            MinValueValidator(
                0,
                "Professional experience cannot be negative"
            )
        ]
    )

    class Meta:
        verbose_name = "driver"
        verbose_name_plural = "drivers"
        ordering = ["last_name"]

    def __str__(self):
        return f"{self.last_name} {self.phone_number}"

    def get_absolute_url(self):
        # used by Create/UpdateView as redirect after a successful save
        return reverse("harvest_app:driver-detail", kwargs={"pk": self.pk})


class Trailer(models.Model):
    TRAILER_TYPE_CHOICES = [
        ("grain_cart", "Grain cart"),
        ("tipper_trailer", "Tipper trailer"),
        ("grain_semi_trailer", "Grain semi-trailer"),
        ("self_loading_hay_trailer", "Self loading hay trailer"),
    ]
    trailer_type = models.CharField(
        max_length=50,
        choices=TRAILER_TYPE_CHOICES
    )
    capacity = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[
            MinValueValidator(
                1,
                "Minimum capacity must be more than 0"
            ),
            MaxValueValidator(
                24,
                "Maximum capacity cannot be more than 24 tons"
            )
        ]
    )
    license_plate = models.CharField(max_length=10, unique=True)

    class Meta:
        ordering = ["trailer_type"]

    def __str__(self):
        return f"{self.get_trailer_type_display()} ({self.license_plate})"


class Vehicle(models.Model):
    VEHICLE_TYPE_CHOICES = [
        ("combine_harvester", "Combine Harvester"),
        ("tractor", "Tractor"),
        ("truck", "Truck"),
    ]
    vehicle_type = models.CharField(
        max_length=50,
        choices=VEHICLE_TYPE_CHOICES
    )
    model = models.CharField(max_length=255)
    # Optional: combine harvesters don't carry cargo (validated in VehicleForm)
    load_capacity = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[
            MinValueValidator(
                1,
                "Minimum capacity must be more than 0"
            ),
            MaxValueValidator(
                40,
                "Maximum capacity cannot be more than 40 tons"
            )
        ]
    )
    license_plate = models.CharField(max_length=10, unique=True)

    class Meta:
        ordering = ["vehicle_type"]

    def __str__(self):
        return (f"{self.get_vehicle_type_display()}"
                f" ({self.license_plate})"
                )


class Harvest(models.Model):
    STATUS_CHOICES = [
        ("scheduled", "Scheduled"),
        ("in_progress", "In progress"),
        ("completed", "Completed"),
    ]
    status = models.CharField(
        max_length=50,
        choices=STATUS_CHOICES,
        default="scheduled"
    )
    start_date = models.DateTimeField()
    field = models.ForeignKey(
        Field,
        on_delete=models.PROTECT
    )
    crop = models.ForeignKey(
        Crop,
        on_delete=models.PROTECT
    )
    # M2M through HarvestVehicle: each vehicle in a harvest
    # also needs a driver and an optional trailer
    vehicles = models.ManyToManyField(
        Vehicle,
        through="HarvestVehicle",
        related_name="harvests"
    )
    storage = models.ForeignKey(
        Storage,
        on_delete=models.PROTECT
    )

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.status} {self.start_date} {self.field}"

    def get_absolute_url(self):
        # used by Create/UpdateView as redirect after a successful save
        return reverse("harvest_app:harvest-detail", kwargs={"pk": self.pk})


class HarvestVehicle(models.Model):
    """One vehicle + driver (+ trailer) assigned to a harvest."""
    harvest = models.ForeignKey(
        Harvest,
        on_delete=models.CASCADE,
        related_name="assignments"
    )
    # related_name is used in VehicleDeleteView to check
    # if the vehicle is already in a harvest
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.PROTECT,
        related_name="harvest_vehicles"
    )
    driver = models.ForeignKey(
        Driver,
        on_delete=models.PROTECT
    )
    trailer = models.ForeignKey(
        Trailer,
        blank=True,
        null=True,
        on_delete=models.SET_NULL
    )

    def __str__(self):
        return f"{self.vehicle} - {self.driver}"


class HarvestArchive(models.Model):
    """
    Snapshot of a finished harvest. Names are stored as plain text
    and vehicles as JSON, so the archive doesn't depend on
    objects that may be deleted later.
    """
    start_date = models.DateTimeField()
    field_name = models.CharField(max_length=255)
    crop_name = models.CharField(max_length=255)
    storage_name = models.CharField(max_length=255)
    vehicles_info = models.JSONField(default=list)
    end_date = models.DateTimeField(auto_now_add=True)
    tons_harvested = models.DecimalField(
        validators=[MinValueValidator(
            1,
            "Amount of harvested tons cannot be less then 1")
        ],
        decimal_places=2,
        max_digits=10
    )

    class Meta:
        ordering = ["start_date"]

    def __str__(self):
        return (f"Harvest from {self.start_date} to "
                f"{self.end_date} on {self.field_name}")

    def get_absolute_url(self):
        # used by Create/UpdateView as redirect after a successful save
        return reverse("harvest_app:harvest-archive-detail",
                       kwargs={"pk": self.pk})
