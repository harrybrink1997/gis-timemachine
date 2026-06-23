class Flight < ApplicationRecord
  include Uuidv7

  belongs_to :location

  validates :flight_date_time, presence: true

  def local_time
    flight_date_time.in_time_zone(location.timezone)
  end

  def formatted_local_time
    local_time.strftime("%Y-%m-%d %H:%M %Z")
  end
end
