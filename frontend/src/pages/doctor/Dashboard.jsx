import { motion } from 'framer-motion';

function DoctorDashboard() {
  return (
    <div className="min-h-screen bg-black p-8">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
      >
        <div className="flex items-center justify-between mb-12">
          <div>
            <h1 className="text-3xl font-bold text-white mb-1">BookMyDoctor</h1>
            <p className="text-gray-500">Doctor Dashboard</p>
          </div>
          <button className="px-4 py-2 border border-gray-700 text-white rounded hover:bg-gray-900 transition-colors">
            Logout
          </button>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          {[
            { label: "Today's Appointments", value: '8' },
            { label: 'Upcoming', value: '15' },
            { label: 'Total Patients', value: '125' },
            { label: 'Video Calls', value: '32' },
          ].map((stat, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.4, delay: index * 0.05 }}
            >
              <div className="border border-gray-900 p-6 rounded hover:border-gray-700 transition-colors">
                <div className="text-4xl font-bold text-white mb-2">
                  {stat.value}
                </div>
                <div className="text-sm text-gray-500 uppercase tracking-wider">
                  {stat.label}
                </div>
              </div>
            </motion.div>
          ))}
        </div>

        {/* Today's Schedule */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.3 }}
        >
          <div className="border border-gray-900 rounded">
            <div className="p-6 border-b border-gray-900">
              <h2 className="text-xl font-semibold text-white">Today's Schedule</h2>
              <p className="text-gray-500 text-sm mt-1">Your appointments for today</p>
            </div>
            <div className="p-6">
              <div className="space-y-4">
                {[
                  { time: '09:00 AM', patient: 'John Doe', type: 'Online', status: 'Confirmed' },
                  { time: '09:30 AM', patient: 'Jane Smith', type: 'Offline', status: 'Confirmed' },
                  { time: '10:00 AM', patient: 'Bob Johnson', type: 'Online', status: 'Completed' },
                  { time: '10:30 AM', patient: 'Alice Brown', type: 'Offline', status: 'Confirmed' },
                ].map((appointment, index) => (
                  <div key={index} className="flex items-center justify-between p-4 bg-gray-900 rounded hover:bg-gray-800 transition-colors">
                    <div className="flex items-center gap-4">
                      <div className="text-white font-medium w-28">{appointment.time}</div>
                      <div>
                        <div className="text-white">{appointment.patient}</div>
                        <div className="text-sm text-gray-500">{appointment.type}</div>
                      </div>
                    </div>
                    <div className={`px-3 py-1 rounded text-xs font-medium ${
                      appointment.status === 'Completed' 
                        ? 'bg-gray-800 text-gray-400' 
                        : 'bg-gray-800 text-white'
                    }`}>
                      {appointment.status}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </div>
  );
}

export default DoctorDashboard;
