# frozen_string_literal: true

class FlightDetailsComponent < ViewComponent::Base
  def initialize(flight:)
    @flight = flight
  end

  private

  attr_reader :flight
end
