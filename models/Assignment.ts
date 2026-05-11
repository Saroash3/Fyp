import mongoose, { Schema, Document } from 'mongoose';

export interface IAssignment extends Document {
  teacherId: mongoose.Types.ObjectId;
  sceneId: mongoose.Types.ObjectId;
  studentId: mongoose.Types.ObjectId;
  assignedDate: Date;
}

const AssignmentSchema: Schema = new Schema(
  {
    teacherId: { type: Schema.Types.ObjectId, ref: 'Teacher', required: true },
    sceneId: { type: Schema.Types.ObjectId, ref: 'Scene', required: true },
    studentId: { type: Schema.Types.ObjectId, ref: 'Student', required: true },
    assignedDate: { type: Date, default: Date.now },
  },
  { timestamps: true }
);

export default mongoose.models.Assignment || mongoose.model<IAssignment>('Assignment', AssignmentSchema);
