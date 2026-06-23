class Location < ApplicationRecord
  include Uuidv7

  has_many :flights, dependent: :destroy

  attr_accessor :lon, :lat

  validates :name, presence: true, length: { maximum: 255 }
  validates :point, presence: true
  validates :timezone, presence: true, length: { maximum: 64 }
  validates :lon, presence: true, numericality: { greater_than_or_equal_to: -180, less_than_or_equal_to: 180 }
  validates :lat, presence: true, numericality: { greater_than_or_equal_to: -90, less_than_or_equal_to: 90 }

  before_validation :build_point_from_coordinates

  def lon
    @lon || point&.x
  end

  def lat
    @lat || point&.y
  end

  def set_point!(lon:, lat:)
    self.lon = lon
    self.lat = lat
    build_point_from_coordinates
  end

  private

  def build_point_from_coordinates
    return if lon.blank? || lat.blank?

    self.point = factory.point(lon.to_f, lat.to_f)
  end

  def factory
    RGeo::Geographic.spherical_factory(srid: 4326)
  end
end
