from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Q, Sum
from django.http.response import HttpResponseRedirect
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import ListView
from django.views.generic.detail import DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from harvest_app.forms import (
    FieldForm, CropForm, StorageForm,
    DriverForm, TrailerForm, VehicleForm,
    HarvestForm, HarvestVehicleForm, HarvestArchiveForm, SearchForm
)
from harvest_app.models import (
    Field, Crop, Storage,
    Driver, Trailer, Vehicle,
    Harvest, HarvestArchive, HarvestVehicle
)


def index(request):
    num_visits = request.session.get("num_visits", 0)
    request.session["num_visits"] = num_visits + 1

    context = {
        "num_visits": num_visits + 1,
        "num_fields": Field.objects.count(),
        "num_crops": Crop.objects.count(),
        "num_storages": Storage.objects.count(),
        "num_drivers": Driver.objects.count(),
        "num_vehicles": Vehicle.objects.count(),
        "num_trailers": Trailer.objects.count(),
        "total_area": Field.objects.aggregate(
            total=Sum("area")
        )["total"] or 0,
        "active_harvests": Harvest.objects.filter(
            status="in_progress"
        ).count(),
        "upcoming_harvests": Harvest.objects.filter(
            status="scheduled",
            start_date__gte=timezone.now()
        ).select_related("field", "crop").order_by("start_date")[:5],
    }

    return render(request, "harvest_app/index.html", context=context)


class FieldListView(LoginRequiredMixin, ListView):
    model = Field
    paginate_by = 5

    # search_form is saved on self so get_context_data can reuse it
    def get_queryset(self):
        queryset = super().get_queryset()
        # SearchForm is always bound and valid, even without GET params
        # (required=False), so an empty search returns all records
        # and select_related always applies.
        self.search_form = SearchForm(self.request.GET)
        if self.search_form.is_valid():
            return queryset.filter(
                name__icontains=self.search_form.cleaned_data["search_query"]
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = self.search_form
        return context


class FieldCreateView(LoginRequiredMixin, CreateView):
    model = Field
    form_class = FieldForm
    success_url = reverse_lazy("harvest_app:field-list")


class FieldUpdateView(LoginRequiredMixin, UpdateView):
    model = Field
    fields = "__all__"
    success_url = reverse_lazy("harvest_app:field-list")


class FieldDeleteView(LoginRequiredMixin, DeleteView):
    model = Field
    success_url = reverse_lazy("harvest_app:field-list")


class CropListView(LoginRequiredMixin, ListView):
    model = Crop
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        self.search_form = SearchForm(self.request.GET)
        if self.search_form.is_valid():
            return queryset.filter(
                name__icontains=self.search_form.cleaned_data["search_query"]
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = self.search_form
        return context


class CropCreateView(LoginRequiredMixin, CreateView):
    model = Crop
    form_class = CropForm
    success_url = reverse_lazy("harvest_app:crop-list")


class CropUpdateView(LoginRequiredMixin, UpdateView):
    model = Crop
    fields = "__all__"
    success_url = reverse_lazy("harvest_app:crop-list")


class CropDeleteView(LoginRequiredMixin, DeleteView):
    model = Crop
    success_url = reverse_lazy("harvest_app:crop-list")


class StorageListView(LoginRequiredMixin, ListView):
    model = Storage
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        self.search_form = SearchForm(self.request.GET)
        if self.search_form.is_valid():
            return queryset.filter(
                name__icontains=self.search_form.cleaned_data["search_query"]
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = self.search_form
        return context


class StorageCreateView(LoginRequiredMixin, CreateView):
    model = Storage
    form_class = StorageForm
    success_url = reverse_lazy("harvest_app:storage-list")


class StorageUpdateView(LoginRequiredMixin, UpdateView):
    model = Storage
    fields = "__all__"
    success_url = reverse_lazy("harvest_app:storage-list")


class StorageDeleteView(LoginRequiredMixin, DeleteView):
    model = Storage
    success_url = reverse_lazy("harvest_app:storage-list")


class DriverListView(LoginRequiredMixin, ListView):
    model = Driver
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        self.search_form = SearchForm(self.request.GET)
        if self.search_form.is_valid():
            return queryset.filter(
                Q(first_name__icontains=self.search_form.cleaned_data[
                    "search_query"
                ])
                |
                Q(last_name__icontains=self.search_form.cleaned_data[
                    "search_query"
                ])
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = self.search_form
        return context


class DriverCreateView(LoginRequiredMixin, CreateView):
    model = Driver
    form_class = DriverForm
    success_url = reverse_lazy("harvest_app:driver-list")


class DriverDetailView(LoginRequiredMixin, DetailView):
    model = Driver


class DriverUpdateView(LoginRequiredMixin, UpdateView):
    model = Driver
    form_class = DriverForm


class DriverDeleteView(LoginRequiredMixin, DeleteView):
    model = Driver
    success_url = reverse_lazy("harvest_app:driver-list")


class TrailerListView(LoginRequiredMixin, ListView):
    model = Trailer
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        self.search_form = SearchForm(self.request.GET)
        if self.search_form.is_valid():
            return queryset.filter(
                Q(license_plate__icontains=self.search_form.cleaned_data[
                    "search_query"
                ])
                |
                Q(trailer_type__icontains=self.search_form.cleaned_data[
                    "search_query"
                ])
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = self.search_form
        return context


class TrailerCreateView(LoginRequiredMixin, CreateView):
    model = Trailer
    form_class = TrailerForm
    success_url = reverse_lazy("harvest_app:trailer-list")


class TrailerUpdateView(LoginRequiredMixin, UpdateView):
    model = Trailer
    fields = "__all__"
    success_url = reverse_lazy("harvest_app:trailer-list")


class TrailerDeleteView(LoginRequiredMixin, DeleteView):
    model = Trailer
    success_url = reverse_lazy("harvest_app:trailer-list")


class VehicleListView(LoginRequiredMixin, ListView):
    model = Vehicle
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        self.search_form = SearchForm(self.request.GET)
        if self.search_form.is_valid():
            return queryset.filter(
                Q(vehicle_type__icontains=self.search_form.cleaned_data[
                    "search_query"

                ])
                |
                Q(model__icontains=self.search_form.cleaned_data[
                    "search_query"

                ])
                |
                Q(license_plate__icontains=self.search_form.cleaned_data[
                    "search_query"

                ])
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = self.search_form
        return context


class VehicleCreateView(LoginRequiredMixin, CreateView):
    model = Vehicle
    form_class = VehicleForm
    success_url = reverse_lazy("harvest_app:vehicle-list")


class VehicleUpdateView(LoginRequiredMixin, UpdateView):
    model = Vehicle
    form_class = VehicleForm
    success_url = reverse_lazy("harvest_app:vehicle-list")


class VehicleDeleteView(LoginRequiredMixin, DeleteView):
    model = Vehicle
    success_url = reverse_lazy("harvest_app:vehicle-list")

    def form_valid(self, form):
        # Block deletion if the vehicle is assigned to any harvest
        self.object = self.get_object()
        if self.object.harvest_vehicles.exists():
            messages.error(self.request, "Vehicle is in harvest. "
                                         "Delete it from harvest first.")
            return redirect(self.request.path)
        return super().form_valid(form)


class HarvestListView(LoginRequiredMixin, ListView):
    model = Harvest
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        self.search_form = SearchForm(self.request.GET)
        if self.search_form.is_valid():
            return queryset.filter(
                Q(field__name__icontains=self.search_form.cleaned_data[
                    "search_query"
                ])
                |
                Q(crop__name__icontains=self.search_form.cleaned_data[
                    "search_query"
                ])
                |
                Q(storage__name__icontains=self.search_form.cleaned_data[
                    "search_query"
                ])
            ).select_related("crop", "field", "storage")
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = self.search_form
        return context


class HarvestCreateView(LoginRequiredMixin, CreateView):
    model = Harvest
    form_class = HarvestForm


class HarvestDetailView(LoginRequiredMixin, DetailView):
    def get_queryset(self):
        return Harvest.objects.select_related(
            "crop", "field", "storage"
        ).prefetch_related(
            "assignments__driver",
            "assignments__vehicle",
            "assignments__trailer"
        )


class HarvestUpdateView(LoginRequiredMixin, UpdateView):
    model = Harvest
    form_class = HarvestForm


class HarvestDeleteView(LoginRequiredMixin, DeleteView):
    model = Harvest
    success_url = reverse_lazy("harvest_app:harvest-list")


class HarvestVehicleCreateView(LoginRequiredMixin, CreateView):
    model = HarvestVehicle
    form_class = HarvestVehicleForm
    context_object_name = "harvest_vehicle"
    template_name = "harvest_app/harvest_vehicle_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["harvest"] = get_object_or_404(
            Harvest, pk=self.kwargs["pk"]
        )
        return kwargs

    # "save_and_add" button keeps the user on the page
    # to add several vehicles in a row
    def form_valid(self, form):
        form.save()
        action = self.request.POST.get("action")
        if action == "save_and_add":
            return redirect(self.request.path)
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse(
            "harvest_app:harvest-detail",
            kwargs={"pk": self.kwargs["pk"]}
        )


class HarvestVehicleUpdateView(LoginRequiredMixin, UpdateView):
    model = HarvestVehicle
    form_class = HarvestVehicleForm
    context_object_name = "harvest_vehicle"
    template_name = "harvest_app/harvest_vehicle_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["harvest"] = self.object.harvest
        return kwargs

    def get_success_url(self):
        return reverse(
            "harvest_app:harvest-detail",
            kwargs={"pk": self.object.harvest.pk}
        )


class HarvestVehicleDeleteView(LoginRequiredMixin, DeleteView):
    context_object_name = "harvest_vehicle"
    template_name = "harvest_app/harvest_vehicle_confirm_delete.html"

    def get_queryset(self):
        return HarvestVehicle.objects.select_related(
            "harvest__field", "vehicle", "driver", "trailer"
        )

    def get_success_url(self):
        return reverse(
            "harvest_app:harvest-detail",
            kwargs={"pk": self.object.harvest.pk}
        )


class HarvestArchiveList(LoginRequiredMixin, ListView):
    model = HarvestArchive
    context_object_name = "harvest_archive_list"
    template_name = "harvest_app/harvest_archive_list.html"
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        self.search_form = SearchForm(self.request.GET)
        if self.search_form.is_valid():
            return queryset.filter(
                Q(field_name__icontains=self.search_form.cleaned_data[
                    "search_query"
                ])
                |
                Q(crop_name__icontains=self.search_form.cleaned_data[
                    "search_query"
                ])
                |
                Q(storage_name__icontains=self.search_form.cleaned_data[
                    "search_query"
                ])
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = self.search_form
        return context


class HarvestArchiveCreateView(LoginRequiredMixin, CreateView):
    form_class = HarvestArchiveForm
    template_name = "harvest_app/harvest_archive_form.html"
    success_url = reverse_lazy("harvest_app:harvest-archive-list")

    def dispatch(self, request, *args, **kwargs):
        self.harvest = get_object_or_404(
            Harvest.objects.select_related(
                "crop", "field", "storage"
            ).prefetch_related(
                "assignments__driver",
                "assignments__vehicle",
                "assignments__trailer"
            ),
            pk=kwargs["pk"]
        )
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["harvest"] = self.harvest
        return context

    def form_valid(self, form):
        """
        Archive a harvest: copy its data into HarvestArchive as plain
        values / JSON, then delete the harvest. Snapshot is used so the
        archive stays intact even if field, crop or vehicles are deleted later.
        """
        harvest = self.harvest
        vehicles_list = []

        for assignment in harvest.assignments.all():
            vehicle = assignment.vehicle
            driver = assignment.driver
            trailer = assignment.trailer

            vehicle_data = {
                "vehicle_type": vehicle.get_vehicle_type_display(),
                "vehicle_model": vehicle.model,
                "vehicle_license_plate": vehicle.license_plate,
                "driver_first_name": driver.first_name,
                "driver_last_name": driver.last_name,
                "driver_phone_number": driver.phone_number
            }

            if trailer:
                vehicle_data[
                    "trailer_type"] = trailer.get_trailer_type_display()
                vehicle_data["trailer_license_plate"] = trailer.license_plate

            vehicles_list.append(vehicle_data)

        form.instance.start_date = harvest.start_date
        form.instance.field_name = harvest.field.name
        form.instance.crop_name = harvest.crop.name
        form.instance.storage_name = harvest.storage.name
        form.instance.vehicles_info = vehicles_list
        # Atomic: don't lose the harvest if archive creation fails
        with transaction.atomic():
            response = super().form_valid(form)
            harvest.delete()
        return response


class HarvestArchiveDeleteView(LoginRequiredMixin, DeleteView):
    model = HarvestArchive
    context_object_name = "harvest_archive"
    template_name = "harvest_app/harvest_archive_confirm_delete.html"
    success_url = reverse_lazy("harvest_app:harvest-archive-list")


class HarvestArchiveUpdateView(LoginRequiredMixin, UpdateView):
    model = HarvestArchive
    context_object_name = "harvest_archive"
    fields = ["tons_harvested"]
    template_name = "harvest_app/harvest_archive_update_form.html"


class HarvestArchiveDetailView(LoginRequiredMixin, DetailView):
    model = HarvestArchive
    template_name = "harvest_app/harvest_archive_detail.html"
    context_object_name = "harvest_archive"
