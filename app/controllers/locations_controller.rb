class LocationsController < ApplicationController
  def index
    @locations = Location.order(created_at: :desc)
    @location = Location.new
  end

  def show
    @location = Location.find(params[:id])
    @flights = @location.flights.order(flight_date_time: :desc)
  end

  def create
    @location = Location.new(location_params)
    @location.timezone = TimezoneLookup.call(lat: @location.lat, lon: @location.lon)

    if @location.save
      respond_to do |format|
        format.turbo_stream
        format.html { redirect_to @location, notice: "Location created." }
      end
    else
      @locations = Location.order(created_at: :desc)
      render :index, status: :unprocessable_entity
    end
  rescue TimezoneLookup::NotFound => e
    @location = Location.new(location_params)
    @location.errors.add(:base, e.message)
    @locations = Location.order(created_at: :desc)
    render :index, status: :unprocessable_entity
  end

  private

  def location_params
    params.require(:location).permit(:name, :lon, :lat)
  end
end
