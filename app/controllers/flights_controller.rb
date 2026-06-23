class FlightsController < ApplicationController
  def index
    @flights = Flight.includes(:location).order(flight_date_time: :desc)
  end

  def show
    @flight = Flight.includes(:location).find(params[:id])
  end
end
