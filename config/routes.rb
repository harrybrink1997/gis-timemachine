Rails.application.routes.draw do
  get "up" => "rails/health#show", as: :rails_health_check

  root "dashboard#index"

  resources :locations, only: %i[index create show] do
    resources :flights, only: %i[new create], module: :locations
  end

  resources :flights, only: %i[index show]
end
