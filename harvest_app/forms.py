from django import forms
from django.utils import timezone
from harvest_app.models import (
    Field, Crop, Storage,
    Driver, Trailer, Vehicle, Harvest, HarvestVehicle, HarvestArchive
)


class SearchForm(forms.Form):
    # required=False: empty search returns the full list
    search_query = forms.CharField(
        max_length=255,
        required=False,
        label="",
        widget=forms.TextInput(
            attrs={"placeholder": "Search"}
        )
    )


class FieldForm(forms.ModelForm):
    class Meta:
        model = Field
        fields = "__all__"


class CropForm(forms.ModelForm):
    class Meta:
        model = Crop
        fields = "__all__"


class StorageForm(forms.ModelForm):
    class Meta:
        model = Storage
        fields = "__all__"


class DriverForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = [
            "first_name",
            "last_name",
            "phone_number",
            "professional_experience",
            "hire_date"
        ]
        widgets = {
            "hire_date": forms.DateInput(
                attrs={"type": "date"},
            )
        }


class TrailerForm(forms.ModelForm):
    class Meta:
        model = Trailer
        fields = "__all__"


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = "__all__"

    def clean(self):
        cleaned_data = super().clean()
        vehicle_type = cleaned_data.get("vehicle_type")
        load_capacity = cleaned_data.get("load_capacity")
        if vehicle_type == "combine_harvester" and load_capacity is not None:
            self.add_error(
                "load_capacity",
                "Only tractor and truck can have load capacity. "
                "Delete this value"
            )
        return cleaned_data


class HarvestForm(forms.ModelForm):
    class Meta:
        model = Harvest
        fields = [
            "status",
            "start_date",
            "field",
            "crop",
            "storage"
        ]
        widgets = {
            "start_date": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            )
        }

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get("status")
        start_date = cleaned_data.get("start_date")

        # Completed harvest can't be created
        if status == "completed":
            self.add_error(
                "status",
                "Completed harvest cannot be created."
            )

        # Past-date check applies only on creation (no pk yet),
        # so existing harvests can still be edited.
        if (not self.instance.pk
                and start_date is not None
                and start_date < timezone.now()):
            self.add_error(
                "start_date",
                "You cannot create harvest in passed dates."
            )
        return cleaned_data


class HarvestVehicleForm(forms.ModelForm):
    class Meta:
        model = HarvestVehicle
        fields = ["vehicle", "driver", "trailer"]

    def __init__(self, *args, **kwargs):
        # The harvest is not a form field, so the view passes it in
        self.harvest = kwargs.pop("harvest")
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        vehicle = cleaned_data.get("vehicle")
        driver = cleaned_data.get("driver")
        trailer = cleaned_data.get("trailer")

        # Other assignments of the same harvest. Exclude the current one,
        # otherwise editing would fail on "already in this harvest".
        other_vehicles = HarvestVehicle.objects.filter(
            harvest=self.harvest
        ).exclude(
            pk=self.instance.pk
        )

        if vehicle and other_vehicles.filter(
                vehicle=vehicle
        ).exists():
            self.add_error(
                "vehicle",
                "This vehicle is already in this harvest."
            )

        if driver and other_vehicles.filter(
                driver=driver
        ).exists():
            self.add_error("driver", "This driver is already in this harvest.")

        if trailer and other_vehicles.filter(
                trailer=trailer
        ).exists():
            self.add_error(
                "trailer",
                "This trailer is already in this harvest."
            )

        if vehicle:
            if vehicle.vehicle_type == "combine_harvester" and trailer:
                self.add_error(
                    "trailer",
                    "Trailer cannot be attached to combine harvester"
                )

            if vehicle.vehicle_type in ("tractor", "truck") and not trailer:
                self.add_error(
                    "trailer",
                    "Trucks and tractors must have trailers"
                )

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)

        # "harvest" is not in the form fields, so set it manually
        instance.harvest = self.harvest

        if commit:
            instance.save()

        return instance


class HarvestArchiveForm(forms.ModelForm):
    class Meta:
        model = HarvestArchive
        fields = ["tons_harvested"]
