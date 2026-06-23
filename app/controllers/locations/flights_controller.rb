module Locations
  class FlightsController < ApplicationController
    before_action :set_location

    def new
      @flight = @location.flights.build
    end

    def create
      @flight = @location.flights.build
      local_time = ActiveSupport::TimeZone[@location.timezone].parse(flight_params[:flight_date_time])

      unless local_time
        @flight.errors.add(:flight_date_time, "is invalid")
        return render :new, status: :unprocessable_entity
      end

      @flight.flight_date_time = local_time.utc

      if @flight.save
        respond_to do |format|
          format.turbo_stream if turbo_frame_request?
          format.html { redirect_to @location, notice: "Flight recorded." }
        end
      else
        render :new, status: :unprocessable_entity
      end
    end

    private

    def set_location
      @location = Location.find(params[:location_id])
    end

    def flight_params
      params.require(:flight).permit(:flight_date_time)
    end
  end
end
