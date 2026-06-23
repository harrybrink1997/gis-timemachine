class CreateLocationsAndFlights < ActiveRecord::Migration[8.1]
  def change
    enable_extension "postgis" unless extension_enabled?("postgis")

    create_table :locations, id: :uuid do |t|
      t.string :name, null: false, limit: 255
      t.st_point :point, geographic: false, srid: 4326, null: false
      t.string :timezone, null: false, limit: 64
      t.timestamps
    end

    create_table :flights, id: :uuid do |t|
      t.references :location, null: false, foreign_key: true, type: :uuid
      t.datetime :flight_date_time, null: false
      t.timestamps
    end
  end
end
