import { Controller } from "@hotwired/stimulus"

export default class extends Controller {
  static targets = ["lon", "lat"]

  locate() {
    if (!navigator.geolocation) {
      alert("Geolocation is not supported by this browser.")
      return
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        this.lonTarget.value = position.coords.longitude.toFixed(6)
        this.latTarget.value = position.coords.latitude.toFixed(6)
      },
      (error) => {
        alert(`Unable to retrieve your location: ${error.message}`)
      }
    )
  }
}
