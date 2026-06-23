# frozen_string_literal: true

class LocationRowComponent < ViewComponent::Base
  def initialize(location:)
    @location = location
  end

  private

  attr_reader :location
end
