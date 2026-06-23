class TimezoneLookup
  class NotFound < StandardError; end

  def self.call(lat:, lon:)
    tz_name = TZF.tz_name(lat.to_f, lon.to_f)
    raise NotFound, "No timezone found for coordinates (#{lat}, #{lon})" if tz_name.blank?

    tz_name
  end
end
