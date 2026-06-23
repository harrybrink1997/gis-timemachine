# frozen_string_literal: true

class FlightRowComponent < ViewComponent::Base
  def initialize(flight:, show_location: true)
    @flight = flight
    @show_location = show_location
  end

  private

  attr_reader :flight, :show_location
end
