module Uuidv7
  extend ActiveSupport::Concern

  included do
    before_create :assign_uuidv7, if: -> { id.blank? }
  end

  private

  def assign_uuidv7
    self.id = UUID7.generate
  end
end
